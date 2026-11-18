// repro.hip - standalone reproducer for the suspected SDMA H2D stall at ggml's set_tensor.
//
// Mimics a llama.cpp (ggml-cuda, HIP vendor build) server on N GPUs: per GPU,
// one or more "copy" threads do hipMemcpyAsync from PINNED host memory (default; at the AXS stall
// site the graph-input source is a ROCm_Host buffer from hipHostMalloc: llama-context.cpp:562-568,
// ggml-backend.cpp:1353-1356, ggml-cuda.cu:1584 + vendors/hip.h:87; --pageable is the control) then
// hipStreamSynchronize (the shape of ggml_backend_cuda_buffer_set_tensor,
// ggml/src/ggml-cuda/ggml-cuda.cu:829-835), while one "compute" thread per GPU
// launches a trivial kernel loop on a second stream (the shape of graph
// execution on cuda_ctx->stream(), ggml-cuda.cu:2996 / common.cuh:1536).
// A watchdog (main thread) prints heartbeats and declares HANG (exit 3) when a
// copy thread has made no progress for --hang-timeout seconds.
//
// --ggml selects the closest model of ggml's server path (pinned source, hipStreamPerThread for copy and
// sync, log-uniform 16 B..256 MiB, 2 GPUs, one uploader thread per GPU, kernels on a separate created
// non-blocking stream). --mmap-pressure PATH adds CPU threads that fault random 4 KiB rows of a read-only
// mmap of PATH (the lazy-mode get_rows over the engram table, qwen4exp.cpp:1419-1421) and makes each
// uploader memcpy rows from that mapping into its pinned source right before each upload.
//
// Exit codes: 0 normal, 2 usage/HIP error, 3 HANG, 4 no copies completed or no mmap rows read
// (guards against a false PASS where nothing ran).
#include <hip/hip_runtime.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cinttypes>
#include <cstdio>
#include <cstdlib>
#include <cerrno>
#include <cstring>
#include <memory>
#include <random>
#include <string>
#include <thread>
#include <vector>

#include <fcntl.h>
#include <signal.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

#define HIP_CHECK(expr)                                                                      \
    do {                                                                                     \
        hipError_t err_ = (expr);                                                            \
        if (err_ != hipSuccess) {                                                            \
            fprintf(stderr, "HIP ERROR %s:%d: %s -> %s (%d)\n", __FILE__, __LINE__, #expr,   \
                    hipGetErrorString(err_), (int) err_);                                    \
            fflush(stderr);                                                                  \
            _exit(2);                                                                        \
        }                                                                                    \
    } while (0)

static uint64_t now_ns() {
    return (uint64_t) std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count();
}

// Elapsed ns from `then` to `now`, clamped to 0. A worker can store a newer timestamp after the watchdog
// sampled `now`; unsigned `now - then` would then wrap to ~1.8e19 and read as an enormous age (false HANG).
static uint64_t age_ns(uint64_t now, uint64_t then) {
    return now > then ? now - then : 0;
}

struct Config {
    double   duration_s    = 60.0;
    int      copy_threads  = 1;           // per GPU
    size_t   max_size      = 64u << 20;   // bytes
    size_t   min_size      = 4;           // bytes; decode-step inputs (token ids, positions) are tens of bytes
    int      n_devices     = 2;           // capped to hipGetDeviceCount
    double   hang_timeout  = 60.0;
    double   heartbeat_s   = 5.0;
    uint64_t seed          = 12345;
    bool     pinned        = true;        // default: hipHostMalloc source (ggml's host buffer at the stall site)
    bool     d2d           = false;
    bool     peer          = false;       // with --device-to-device: source on the other GPU
    bool     stream_per_thread = false;   // use hipStreamPerThread (what ggml does) instead of a created stream
    bool     hold_on_hang  = false;
    int      compute_batch = 32;          // kernel launches per hipStreamSynchronize on the compute stream
    bool     no_compute    = false;
    bool     ggml          = false;       // --ggml preset (applied after parsing, only to values not set explicitly)
    std::string mmap_path;                // --mmap-pressure PATH (empty = off)
    int      mmap_threads  = 2;           // CPU threads faulting random rows of the mapping
    bool     check_args    = false;       // validate + print resolved config, exit 0 before any HIP call
};

static const size_t kSlack = 64 * 1024;   // random offsets inside the buffers
static const size_t kRow   = 4096;        // mmap row granularity (one page)

// Read-only mapping of the --mmap-pressure file (set in parse_args, before any HIP call).
static const uint8_t * g_map      = nullptr;
static size_t          g_map_size = 0;
static size_t          g_map_rows = 0;
static std::atomic<uint64_t> g_sink{0};   // keeps the pressure reads from being optimised away

enum Phase { PH_IDLE = 0, PH_MEMCPY = 1, PH_SYNC = 2, PH_FILL = 3 };
static const char * phase_name(int p) {
    return p == PH_MEMCPY ? "hipMemcpyAsync" : p == PH_SYNC ? "hipStreamSynchronize" :
           p == PH_FILL ? "CPU-fill-from-mmap" : "between-copies";
}

struct alignas(64) CopyState {
    int dev = 0, tid = 0;
    std::atomic<uint64_t> copies{0}, bytes{0}, last_ns{0};
    std::atomic<uint64_t> cur_size{0}, cur_hoff{0}, cur_start_ns{0}, fill_bytes{0};
    std::atomic<int>      phase{PH_IDLE};
    std::atomic<bool>     finished{false};
};
struct alignas(64) MmapState {
    std::atomic<uint64_t> rows{0};
    std::atomic<bool>     finished{false};
};
struct alignas(64) ComputeState {
    int dev = 0;
    std::atomic<uint64_t> launches{0}, last_ns{0};
    std::atomic<bool>     finished{false};
};

static std::atomic<bool> g_stop{false};

__global__ void busy_kernel(float * x, int n, int iters) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) {
        float v = x[i];
        for (int k = 0; k < iters; ++k) {
            v = v * 1.0000001f + 0.5f;
        }
        x[i] = v;
    }
}

static size_t parse_size(const char * s) {
    char * end = nullptr;
    double v = strtod(s, &end);
    size_t mul = 1;
    if (end && *end) {
        switch (*end) {
            case 'k': case 'K': mul = 1ull << 10; break;
            case 'm': case 'M': mul = 1ull << 20; break;
            case 'g': case 'G': mul = 1ull << 30; break;
            default: fprintf(stderr, "bad size suffix in '%s'\n", s); exit(2);
        }
    }
    return (size_t) (v * (double) mul);
}

static void usage(const char * argv0) {
    fprintf(stderr,
        "usage: %s [options]\n"
        "  --duration S          run time in seconds (default 60)\n"
        "  --copy-threads N      copy threads per GPU (default 1)\n"
        "  --ggml                preset modelling ggml's server path: pinned source, hipStreamPerThread for copy+sync,\n"
        "                        sizes log-uniform 16 B..256 MiB, 2 GPUs, one uploader thread per GPU, kernels on a\n"
        "                        separate created non-blocking stream. --min-size/--max-size/--devices/--copy-threads\n"
        "                        given explicitly override it; --pageable/--device-to-device/--peer/--no-compute conflict\n"
        "  --mmap-pressure PATH  CPU threads fault random 4 KiB rows of a read-only mmap of PATH, and each uploader\n"
        "                        memcpys rows from it into its pinned source before every copy (the mapping itself is\n"
        "                        never a copy source). For the AXS run PATH is the shard holding per_layer_token_embd:\n"
        "                        $MODEL_DIR/...-00004-of-00004.gguf (see README)\n"
        "  --mmap-threads N      pressure threads (default 2; 0 = fill only)\n"
        "  --check-args          validate arguments, print the resolved config and exit 0 (no HIP call, no GPU)\n"
        "  --max-size SZ         max copy size, K/M/G suffix ok (default 64M; 256M with --ggml)\n"
        "  --min-size SZ         min copy size, K/M/G suffix ok (default 4 bytes; 16 with --ggml; log-uniform in [min,max])\n"
        "  --devices N           GPUs to use, capped at device count (default 2)\n"
        "  --pinned              hipHostMalloc host buffers (the DEFAULT; ggml's ROCm_Host source at set_tensor)\n"
        "  --pageable            malloc host buffers instead (CONTROL: a host class ggml does not use at this site)\n"
        "  --device-to-device    copy device->device instead of host->device\n"
        "  --peer                with --device-to-device and >=2 GPUs: source is the other GPU (hipMemcpyPeerAsync)\n"
        "  --stream-per-thread   copy on hipStreamPerThread (ggml's choice) instead of a created non-blocking stream\n"
        "  --hang-timeout S      declare HANG after S s without a completed copy (default 60)\n"
        "  --heartbeat S         heartbeat period (default 5)\n"
        "  --hold-on-hang        on HANG keep the process alive (for gdb/perf attach); SIGTERM to leave\n"
        "  --compute-batch N     kernel launches per sync on the compute stream (default 32)\n"
        "  --no-compute          do not run the compute threads\n"
        "  --seed N\n", argv0);
}

// Map PATH read-only (PROT_READ, MAP_SHARED, as llama_mmap does: llama-mmap.cpp:495) and mark it random-access
// (llama.cpp applies POSIX_MADV_RANDOM to the lazy ranges: llama-mmap.cpp:516-518). Never writes the file.
static void map_file(const char * path) {
    int fd = open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) { fprintf(stderr, "--mmap-pressure: open('%s', O_RDONLY): %s\n", path, strerror(errno)); exit(2); }
    struct stat sb;
    if (fstat(fd, &sb) != 0) { fprintf(stderr, "--mmap-pressure: fstat('%s'): %s\n", path, strerror(errno)); exit(2); }
    if (!S_ISREG(sb.st_mode)) { fprintf(stderr, "--mmap-pressure: '%s' is not a regular file\n", path); exit(2); }
    if ((size_t) sb.st_size < kRow) { fprintf(stderr, "--mmap-pressure: '%s' is smaller than %zu bytes\n", path, kRow); exit(2); }
    void * m = mmap(nullptr, (size_t) sb.st_size, PROT_READ, MAP_SHARED, fd, 0);
    if (m == MAP_FAILED) { fprintf(stderr, "--mmap-pressure: mmap('%s'): %s\n", path, strerror(errno)); exit(2); }
    close(fd);
    (void) posix_madvise(m, (size_t) sb.st_size, POSIX_MADV_RANDOM);
    g_map      = (const uint8_t *) m;
    g_map_size = (size_t) sb.st_size;
    g_map_rows = g_map_size / kRow;
}

// CPU side of the lazy get_rows: gather random 4 KiB rows of the mapping into dst, so the pinned source is
// freshly written right before the upload. Returns false if a stop was requested mid-fill.
static bool fill_from_map(char * dst, size_t size, std::mt19937_64 & rng) {
    unsigned n = 0;
    for (size_t off = 0; off < size; ) {
        if ((++n & 255u) == 0 && g_stop.load(std::memory_order_relaxed)) return false;
        const size_t len = std::min(kRow, size - off);
        memcpy(dst + off, g_map + (size_t) (rng() % g_map_rows) * kRow, len);
        off += len;
    }
    return true;
}

static void mmap_thread_fn(MmapState * st, uint64_t seed) {
    std::mt19937_64 rng(seed);
    uint64_t sum = 0;
    while (!g_stop.load(std::memory_order_relaxed)) {
        const uint64_t * p = (const uint64_t *) (g_map + (size_t) (rng() % g_map_rows) * kRow);   // page-aligned
        for (size_t i = 0; i < kRow / 8; ++i) sum += p[i];
        st->rows.fetch_add(1, std::memory_order_relaxed);
    }
    g_sink.fetch_add(sum);
    st->finished.store(true);
}

static Config parse_args(int argc, char ** argv) {
    Config c;
    bool seen_pinned = false, seen_pageable = false, seen_min = false, seen_max = false, seen_dev = false,
         seen_nocompute = false;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto need = [&](const char * name) -> const char * {
            if (i + 1 >= argc) { fprintf(stderr, "missing value for %s\n", name); usage(argv[0]); exit(2); }
            return argv[++i];
        };
        if      (a == "--duration")          c.duration_s   = atof(need("--duration"));
        else if (a == "--copy-threads")      c.copy_threads = atoi(need("--copy-threads"));
        else if (a == "--max-size")          { c.max_size = parse_size(need("--max-size")); seen_max = true; }
        else if (a == "--min-size")          { c.min_size = parse_size(need("--min-size")); seen_min = true; }
        else if (a == "--devices")           { c.n_devices = atoi(need("--devices")); seen_dev = true; }
        else if (a == "--ggml")              c.ggml         = true;
        else if (a == "--mmap-pressure")     c.mmap_path    = need("--mmap-pressure");
        else if (a == "--mmap-threads")      c.mmap_threads = atoi(need("--mmap-threads"));
        else if (a == "--check-args")        c.check_args   = true;
        else if (a == "--hang-timeout")      c.hang_timeout = atof(need("--hang-timeout"));
        else if (a == "--heartbeat")         c.heartbeat_s  = atof(need("--heartbeat"));
        else if (a == "--compute-batch")     c.compute_batch = atoi(need("--compute-batch"));
        else if (a == "--seed")              c.seed         = strtoull(need("--seed"), nullptr, 10);
        else if (a == "--pinned")            { c.pinned = true;  seen_pinned = true; }
        else if (a == "--pageable")          { c.pinned = false; seen_pageable = true; }
        else if (a == "--device-to-device")  c.d2d = true;
        else if (a == "--peer")              c.peer = true;
        else if (a == "--stream-per-thread") c.stream_per_thread = true;
        else if (a == "--hold-on-hang")      c.hold_on_hang = true;
        else if (a == "--no-compute")        { c.no_compute = true; seen_nocompute = true; }
        else if (a == "-h" || a == "--help") { usage(argv[0]); exit(0); }
        else { fprintf(stderr, "unknown option %s\n", a.c_str()); usage(argv[0]); exit(2); }
    }
    if (c.ggml) {
        if (seen_pageable || c.d2d || c.peer || seen_nocompute) {
            fprintf(stderr, "--ggml conflicts with --pageable, --device-to-device, --peer and --no-compute\n");
            exit(2);
        }
        c.pinned = true;
        c.stream_per_thread = true;
        if (!seen_min) c.min_size = 16;
        if (!seen_max) c.max_size = 256u << 20;
        if (!seen_dev) c.n_devices = 2;
    }
    if (c.mmap_threads < 0) {
        fprintf(stderr, "--mmap-threads must be >= 0\n");
        exit(2);
    }
    if (c.copy_threads < 1 || c.n_devices < 1 || c.min_size < 1 || c.max_size < c.min_size || c.duration_s <= 0 ||
        c.hang_timeout <= 0 || c.heartbeat_s <= 0 || c.compute_batch < 1) {
        fprintf(stderr, "invalid option value (need copy-threads>=1, devices>=1, min-size>=1, max-size>=min-size, positive times)\n");
        usage(argv[0]);
        exit(2);
    }
    if (seen_pinned && seen_pageable) {
        fprintf(stderr, "--pinned and --pageable are mutually exclusive\n");
        exit(2);
    }
    if ((seen_pinned || seen_pageable) && c.d2d) {
        fprintf(stderr, "--pinned/--pageable have no effect with --device-to-device (no host buffer); refusing to mislead\n");
        exit(2);
    }
    if (c.peer && !c.d2d) {
        fprintf(stderr, "--peer requires --device-to-device\n");
        exit(2);
    }
    if (!c.mmap_path.empty()) {
        if (c.d2d) {
            fprintf(stderr, "--mmap-pressure fills a host source buffer; it has no effect with --device-to-device\n");
            exit(2);
        }
        map_file(c.mmap_path.c_str());   // read-only; exits 2 on any problem
    } else if (c.mmap_threads != 2) {
        fprintf(stderr, "--mmap-threads has no effect without --mmap-pressure PATH; refusing to mislead\n");
        exit(2);
    }
    return c;
}

// Log-uniform size in [min_size, max_size] with a random mantissa, so sizes are not all powers of two.
static size_t pick_size(std::mt19937_64 & rng, size_t lo, size_t hi) {
    int lo_e = 0, hi_e = 0;
    while ((1ull << (lo_e + 1)) <= lo) ++lo_e;
    while ((1ull << (hi_e + 1)) <= hi) ++hi_e;
    int e = lo_e + (int) (rng() % (uint64_t) (hi_e - lo_e + 1));
    size_t base = 1ull << e;
    size_t s = base + (size_t) (rng() % base);
    if (s < lo) s = lo;
    if (s > hi) s = hi;
    return s;
}

static void copy_thread_fn(const Config * cfg, CopyState * st, int n_dev_total) {
    const int dev = st->dev;
    HIP_CHECK(hipSetDevice(dev));

    hipStream_t stream;
    if (cfg->stream_per_thread) {
        stream = hipStreamPerThread;
    } else {
        HIP_CHECK(hipStreamCreateWithFlags(&stream, hipStreamNonBlocking));
    }

    const size_t bytes = cfg->max_size + kSlack;
    char * dbuf = nullptr;
    HIP_CHECK(hipMalloc((void **) &dbuf, bytes));

    char * hbuf = nullptr;      // H2D source (pinned by default, pageable with --pageable)
    char * src_dev = nullptr;   // D2D source
    int    src_dev_id = dev;
    if (cfg->d2d) {
        if (cfg->peer && n_dev_total >= 2) {
            src_dev_id = (dev + 1) % n_dev_total;
            HIP_CHECK(hipSetDevice(src_dev_id));
            HIP_CHECK(hipMalloc((void **) &src_dev, bytes));
            HIP_CHECK(hipMemset(src_dev, 0x5a, bytes));
            HIP_CHECK(hipDeviceSynchronize());
            hipError_t pe = hipDeviceEnablePeerAccess(dev, 0);   // as the owner of src_dev
            if (pe != hipSuccess && pe != hipErrorPeerAccessAlreadyEnabled) {
                fprintf(stderr, "note: hipDeviceEnablePeerAccess(%d) from %d failed: %s (continuing, staged peer copies)\n",
                        dev, src_dev_id, hipGetErrorString(pe));
                (void) hipGetLastError();
            }
            HIP_CHECK(hipSetDevice(dev));
            pe = hipDeviceEnablePeerAccess(src_dev_id, 0);
            if (pe != hipSuccess && pe != hipErrorPeerAccessAlreadyEnabled) {
                (void) hipGetLastError();
            }
        } else {
            HIP_CHECK(hipMalloc((void **) &src_dev, bytes));
            HIP_CHECK(hipMemset(src_dev, 0x5a, bytes));
            HIP_CHECK(hipDeviceSynchronize());
        }
    } else if (cfg->pinned) {
        HIP_CHECK(hipHostMalloc((void **) &hbuf, bytes, hipHostMallocDefault));
        memset(hbuf, 0x5a, bytes);
    } else {
        hbuf = (char *) malloc(bytes);   // pageable CONTROL (ggml's graph-input source is pinned ROCm_Host at the stall site)
        if (!hbuf) { fprintf(stderr, "malloc(%zu) failed\n", bytes); _exit(2); }
        memset(hbuf, 0x5a, bytes);       // pre-fault so the copy cost is the HIP path, not page faults
    }

    std::mt19937_64 rng(cfg->seed * 1000003ull + (uint64_t) dev * 977ull + (uint64_t) st->tid);
    st->last_ns.store(now_ns());

    while (!g_stop.load(std::memory_order_relaxed)) {
        const size_t size = pick_size(rng, cfg->min_size, cfg->max_size);
        const size_t hoff = (size_t) (rng() % (kSlack / 64)) * 64;   // arbitrary 64B-aligned host offset
        const size_t doff = (size_t) (rng() % (kSlack / 256)) * 256;
        st->cur_size.store(size);
        st->cur_hoff.store(hoff);
        if (g_map && hbuf) {
            // Fresh CPU write of the pinned (or pageable) source from the mmapped file before every upload.
            // Exempt from hang detection (phase FILL): it measures disk/page-fault time, not the SDMA path.
            st->phase.store(PH_FILL);
            if (!fill_from_map(hbuf + hoff, size, rng)) break;
            st->fill_bytes.fetch_add(size, std::memory_order_relaxed);
        }
        st->cur_start_ns.store(now_ns());

        st->phase.store(PH_MEMCPY);
        if (cfg->d2d) {
            if (src_dev_id != dev) {
                HIP_CHECK(hipMemcpyPeerAsync(dbuf + doff, dev, src_dev + hoff, src_dev_id, size, stream));
            } else {
                HIP_CHECK(hipMemcpyAsync(dbuf + doff, src_dev + hoff, size, hipMemcpyDeviceToDevice, stream));
            }
        } else {
            HIP_CHECK(hipMemcpyAsync(dbuf + doff, hbuf + hoff, size, hipMemcpyHostToDevice, stream));
        }
        st->phase.store(PH_SYNC);
        HIP_CHECK(hipStreamSynchronize(stream));

        st->copies.fetch_add(1, std::memory_order_relaxed);
        st->bytes.fetch_add(size, std::memory_order_relaxed);
        st->last_ns.store(now_ns(), std::memory_order_relaxed);
        st->phase.store(PH_IDLE);
    }

    if (!cfg->stream_per_thread) HIP_CHECK(hipStreamDestroy(stream));
    HIP_CHECK(hipFree(dbuf));
    if (src_dev) {
        HIP_CHECK(hipSetDevice(src_dev_id));
        HIP_CHECK(hipFree(src_dev));
        HIP_CHECK(hipSetDevice(dev));
    }
    if (hbuf) {
        if (cfg->pinned) HIP_CHECK(hipHostFree(hbuf)); else free(hbuf);
    }
    st->finished.store(true);
}

static void compute_thread_fn(const Config * cfg, ComputeState * st) {
    HIP_CHECK(hipSetDevice(st->dev));
    hipStream_t stream;   // "second stream": always a created non-blocking stream, like cuda_ctx->stream()
    HIP_CHECK(hipStreamCreateWithFlags(&stream, hipStreamNonBlocking));
    const int n = 1 << 20;
    float * x = nullptr;
    HIP_CHECK(hipMalloc((void **) &x, (size_t) n * sizeof(float)));
    HIP_CHECK(hipMemset(x, 0, (size_t) n * sizeof(float)));
    HIP_CHECK(hipDeviceSynchronize());
    st->last_ns.store(now_ns());

    while (!g_stop.load(std::memory_order_relaxed)) {
        for (int i = 0; i < cfg->compute_batch; ++i) {
            hipLaunchKernelGGL(busy_kernel, dim3((n + 255) / 256), dim3(256), 0, stream, x, n, 256);
        }
        HIP_CHECK(hipGetLastError());
        HIP_CHECK(hipStreamSynchronize(stream));
        st->launches.fetch_add((uint64_t) cfg->compute_batch, std::memory_order_relaxed);
        st->last_ns.store(now_ns(), std::memory_order_relaxed);
    }
    HIP_CHECK(hipStreamDestroy(stream));
    HIP_CHECK(hipFree(x));
    st->finished.store(true);
}

int main(int argc, char ** argv) {
    setvbuf(stdout, nullptr, _IOLBF, 0);
    Config cfg = parse_args(argc, argv);

    if (cfg.check_args) {
        printf("args OK (no HIP call made): preset=%s devices=%d copy_threads_per_gpu=%d min_size=%zu max_size=%zu mode=%s "
               "host=%s stream=%s compute=%s duration=%.0fs hang_timeout=%.0fs mmap=%s",
               cfg.ggml ? "ggml" : "none", cfg.n_devices, cfg.copy_threads, cfg.min_size, cfg.max_size,
               cfg.d2d ? (cfg.peer ? "D2D-peer" : "D2D-same-device") : "H2D",
               cfg.d2d ? "n/a" : (cfg.pinned ? "PINNED(hipHostMalloc)" : "PAGEABLE(malloc)"),
               cfg.stream_per_thread ? "hipStreamPerThread" : "created-nonblocking",
               cfg.no_compute ? "off" : "on", cfg.duration_s, cfg.hang_timeout,
               cfg.mmap_path.empty() ? "off" : cfg.mmap_path.c_str());
        if (!cfg.mmap_path.empty()) printf(" (%zu bytes, %zu rows, %d pressure threads)", g_map_size, g_map_rows, cfg.mmap_threads);
        printf("\n");
        return 0;
    }

    int ndev = 0;
    HIP_CHECK(hipGetDeviceCount(&ndev));
    if (ndev < 1) { fprintf(stderr, "no HIP devices\n"); return 2; }
    if (cfg.ggml && ndev < 2) { fprintf(stderr, "--ggml models two GPUs (devices 0 and 1) but only %d found\n", ndev); return 2; }
    if (cfg.n_devices > ndev) cfg.n_devices = ndev;

    printf("sdma-repro pid=%d devices_used=%d (of %d) copy_threads_per_gpu=%d max_size=%zu min_size=%zu mode=%s host=%s "
           "stream=%s compute=%s duration=%.0fs hang_timeout=%.0fs HSA_ENABLE_SDMA=%s\n",
           (int) getpid(), cfg.n_devices, ndev, cfg.copy_threads, cfg.max_size, cfg.min_size,
           cfg.d2d ? (cfg.peer && cfg.n_devices >= 2 ? "D2D-peer" : "D2D-same-device") : "H2D",
           cfg.d2d ? "n/a" : (cfg.pinned ? "PINNED(hipHostMalloc)" : "PAGEABLE(malloc)"),
           cfg.stream_per_thread ? "hipStreamPerThread" : "created-nonblocking",
           cfg.no_compute ? "off" : "on", cfg.duration_s, cfg.hang_timeout,
           getenv("HSA_ENABLE_SDMA") ? getenv("HSA_ENABLE_SDMA") : "(unset)");
    printf("  preset=%s mmap-pressure=%s", cfg.ggml ? "ggml" : "none", cfg.mmap_path.empty() ? "off" : cfg.mmap_path.c_str());
    if (!cfg.mmap_path.empty()) printf(" (%zu bytes, %zu rows, %d pressure threads, fill before every copy)", g_map_size, g_map_rows, cfg.mmap_threads);
    printf("\n");
    for (int d = 0; d < cfg.n_devices; ++d) {
        hipDeviceProp_t p;
        HIP_CHECK(hipGetDeviceProperties(&p, d));
        printf("  device %d: %s arch=%s\n", d, p.name, p.gcnArchName);
    }

    std::vector<std::unique_ptr<CopyState>>    copy_states;
    std::vector<std::unique_ptr<ComputeState>> comp_states;
    std::vector<std::unique_ptr<MmapState>>    mmap_states;
    if (g_map) for (int i = 0; i < cfg.mmap_threads; ++i) mmap_states.emplace_back(new MmapState());
    for (int d = 0; d < cfg.n_devices; ++d) {
        for (int t = 0; t < cfg.copy_threads; ++t) {
            copy_states.emplace_back(new CopyState());
            copy_states.back()->dev = d;
            copy_states.back()->tid = t;
        }
        if (!cfg.no_compute) {
            comp_states.emplace_back(new ComputeState());
            comp_states.back()->dev = d;
        }
    }

    // Seed every progress timestamp with the launch time, so a thread still in setup (allocations, memset,
    // sync) when the first watchdog check runs has age ~0 rather than age = steady-clock uptime (false HANG).
    const uint64_t t0 = now_ns();
    for (auto & s : copy_states) { s->last_ns.store(t0); s->cur_start_ns.store(t0); }
    for (auto & c : comp_states) c->last_ns.store(t0);

    std::vector<std::thread> threads;
    for (auto & s : copy_states) threads.emplace_back(copy_thread_fn, &cfg, s.get(), cfg.n_devices);
    for (auto & s : comp_states) threads.emplace_back(compute_thread_fn, &cfg, s.get());
    for (size_t i = 0; i < mmap_states.size(); ++i) {
        threads.emplace_back(mmap_thread_fn, mmap_states[i].get(), cfg.seed * 7919ull + 31ull * (uint64_t) i + 1ull);
    }

    uint64_t last_hb = t0, stop_at_ns = 0;
    std::vector<uint64_t> prev_copies(cfg.n_devices, 0), prev_bytes(cfg.n_devices, 0), prev_launch(cfg.n_devices, 0),
                          prev_fill(cfg.n_devices, 0);
    uint64_t prev_rows = 0;
    const uint64_t hang_ns = (uint64_t) (cfg.hang_timeout * 1e9);

    for (;;) {
        std::this_thread::sleep_for(std::chrono::milliseconds(250));
        const uint64_t now = now_ns();

        if (!g_stop.load() && (double) (now - t0) / 1e9 >= cfg.duration_s) {
            g_stop.store(true);
            stop_at_ns = now;
            printf("duration reached, stopping workers\n");
        }

        // Hang detection (copy threads, per spec; compute threads too, so shutdown cannot wait forever).
        for (auto & s : copy_states) {
            if (s->finished.load()) continue;
            const int ph = s->phase.load();
            if (ph == PH_FILL) continue;   // CPU gather from the mmap (disk/page-fault time), not a GPU-copy stall
            // Age since the later of the last completed copy and the start of the current copy call.
            uint64_t age = age_ns(now, std::max(s->last_ns.load(), s->cur_start_ns.load()));
            if (age > hang_ns) {
                uint64_t inflight = age_ns(now, s->cur_start_ns.load());
                printf("HANG: device %d copy-thread %d: no progress for %.1f s; STUCK IN %s; size=%" PRIu64
                       " bytes (%.2f MiB) host_off=%" PRIu64 " in-flight %.1f s; copies_done=%" PRIu64
                       " mode=%s host=%s pid=%d\n",
                       s->dev, s->tid, (double) age / 1e9, phase_name(ph), s->cur_size.load(),
                       (double) s->cur_size.load() / (1 << 20), s->cur_hoff.load(), (double) inflight / 1e9,
                       s->copies.load(), cfg.d2d ? "D2D" : "H2D", cfg.d2d ? "n/a" : (cfg.pinned ? "pinned" : "pageable"),
                       (int) getpid());
                printf("  copy_threads_per_gpu=%d stream=%s preset=%s mmap-pressure=%s\n", cfg.copy_threads,
                       cfg.stream_per_thread ? "hipStreamPerThread" : "created-nonblocking", cfg.ggml ? "ggml" : "none",
                       cfg.mmap_path.empty() ? "off" : cfg.mmap_path.c_str());
                if (!mmap_states.empty()) {
                    uint64_t rows = 0;
                    for (auto & m : mmap_states) rows += m->rows.load();
                    printf("  mmap pressure threads=%zu rows_read=%" PRIu64 "\n", mmap_states.size(), rows);
                }
                if (cfg.copy_threads * cfg.n_devices > 1) {
                    // Counts ALL uploader threads: --ggml runs 1 per GPU = 2 concurrent callers by default, while ggml's
                    // set_tensor is one caller thread alternating devices (ggml-backend.cpp:2083-2122, ggml-cuda.cu:829-835).
                    printf("  NOTE: %d concurrent uploader threads (copy_threads_per_gpu=%d x devices=%d); ggml set_tensor is single-caller. "
                           "If the single-uploader arm (--ggml --devices 1 --copy-threads 1) does not hang, this is a multi-thread HIP "
                           "finding, NOT evidence for the SDMA hypothesis (README: Reading the result)\n",
                           cfg.copy_threads * cfg.n_devices, cfg.copy_threads, cfg.n_devices);
                }
                for (auto & c : comp_states) {
                    printf("  compute device %d: last kernel-batch completion %.1f s ago, launches=%" PRIu64 "\n",
                           c->dev, (double) age_ns(now, c->last_ns.load()) / 1e9, c->launches.load());
                }
                fflush(stdout);
                if (cfg.hold_on_hang) {
                    printf("HOLDING (pid %d) for gdb/perf attach; send SIGTERM to leave\n", (int) getpid());
                    fflush(stdout);
                    for (;;) pause();
                }
                _exit(3);
            }
        }
        for (auto & c : comp_states) {
            if (c->finished.load()) continue;
            uint64_t age = age_ns(now, c->last_ns.load());
            if (age > hang_ns) {
                printf("HANG: device %d COMPUTE thread: no kernel batch completed for %.1f s (launches=%" PRIu64 ") pid=%d\n",
                       c->dev, (double) age / 1e9, c->launches.load(), (int) getpid());
                fflush(stdout);
                _exit(3);
            }
        }

        // Heartbeat
        if ((double) (now - last_hb) / 1e9 >= cfg.heartbeat_s) {
            const double dt = (double) (now - last_hb) / 1e9;
            printf("[%6.1fs]", (double) (now - t0) / 1e9);
            for (int d = 0; d < cfg.n_devices; ++d) {
                uint64_t cp = 0, by = 0, la = 0, fi = 0;
                double max_age = 0;
                for (auto & s : copy_states) {
                    if (s->dev != d) continue;
                    cp += s->copies.load();
                    by += s->bytes.load();
                    fi += s->fill_bytes.load();
                    if (s->finished.load() || s->phase.load() == PH_FILL) continue;
                    double age = (double) age_ns(now, std::max(s->last_ns.load(), s->cur_start_ns.load())) / 1e9;
                    if (age > max_age) max_age = age;
                }
                for (auto & c : comp_states) if (c->dev == d) la += c->launches.load();
                printf("  dev%d %.1f copies/s %.1f MiB/s %.0f kernels/s (max copy age %.1fs)", d,
                       (double) (cp - prev_copies[d]) / dt, (double) (by - prev_bytes[d]) / dt / (1 << 20),
                       (double) (la - prev_launch[d]) / dt, max_age);
                if (g_map) printf(" fill %.1f MiB/s", (double) (fi - prev_fill[d]) / dt / (1 << 20));
                prev_copies[d] = cp; prev_bytes[d] = by; prev_launch[d] = la; prev_fill[d] = fi;
            }
            if (g_map) {
                uint64_t rows = 0;
                for (auto & m : mmap_states) rows += m->rows.load();
                printf("  mmap %.0f rows/s", (double) (rows - prev_rows) / dt);
                prev_rows = rows;
            }
            printf("\n");
            last_hb = now;
        }

        bool all_done = true;
        for (auto & s : copy_states) all_done = all_done && s->finished.load();
        for (auto & c : comp_states) all_done = all_done && c->finished.load();
        if (all_done) break;
        (void) stop_at_ns;
    }

    for (auto & t : threads) t.join();

    int rc = 0;
    const double total_s = (double) (now_ns() - t0) / 1e9;
    for (int d = 0; d < cfg.n_devices; ++d) {
        uint64_t cp = 0, by = 0;
        for (auto & s : copy_states) if (s->dev == d) { cp += s->copies.load(); by += s->bytes.load(); }
        printf("summary dev%d: %" PRIu64 " copies, %.1f MiB total\n", d, cp, (double) by / (1 << 20));
    }
    for (auto & s : copy_states) {
        if (s->copies.load() == 0) {
            printf("FAIL: device %d copy-thread %d completed zero copies\n", s->dev, s->tid);
            rc = 4;
        }
    }
    if (g_map) {
        uint64_t rows = 0, fb = 0;
        for (auto & m : mmap_states) rows += m->rows.load();
        for (auto & s : copy_states) fb += s->fill_bytes.load();
        printf("summary mmap: %" PRIu64 " pressure rows (%.1f MiB) read by %zu threads; %.1f MiB gathered into upload sources\n",
               rows, (double) rows * kRow / (1 << 20), mmap_states.size(), (double) fb / (1 << 20));
        if (!mmap_states.empty() && rows == 0) {
            printf("FAIL: mmap pressure threads read zero rows\n");
            rc = 4;
        }
    }
    printf("%s after %.1f s\n", rc == 0 ? "OK: normal completion" : "FAIL: see above", total_s);
    return rc;
}
