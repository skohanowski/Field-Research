#!/usr/bin/env bash
# Print an environment.md body for a run (entries/<NNNN>-<slug>/runs/<run>/environment.md). Read-only: no files are written,
# no services are started, no GPU workload runs. Hostname, IP addresses and
# user names are never printed (output is also passed through a redaction filter).
#
# Environment variables (all optional):
#   ROCM_PATH      ROCm install prefix                         (default: /opt/rocm)
#   GPU_CLASS_RE   lspci class filter, extended regex          (default: VGA|Display|3D)
#   BUILD_REPOS    space-separated label=path git checkouts whose HEAD commit is
#                  reported; only the label is printed         (default: none)
#   EXTRA_NOTES    free text appended under "Build commits"    (default: none)
#
# Usage: BUILD_REPOS="llama.cpp=$SRC_DIR/llama.cpp" tools/capture_environment.sh > environment.md
set -u
export LC_ALL=C
ROCM_PATH="${ROCM_PATH:-/opt/rocm}"
GPU_CLASS_RE="${GPU_CLASS_RE:-VGA|Display|3D}"
BUILD_REPOS="${BUILD_REPOS:-}"

have() { command -v "$1" >/dev/null 2>&1; }

redact() {
  local h u
  h="$(hostname 2>/dev/null || true)"; u="$(id -un 2>/dev/null || true)"
  sed -E \
    -e 's/(^|[^0-9A-Za-z._-])([0-9]{1,3}\.){3}[0-9]{1,3}($|[^0-9A-Za-z_-]|\.($|[^0-9]))/\1<ip>\3/g' \
    -e "s#${HOME:-/nonexistent}#\$HOME#g" \
    ${h:+-e "s/${h//\//\\/}/<host>/g"} \
    ${u:+-e "s/\\b${u//\//\\/}\\b/<user>/g"}
}

section() { printf '\n## %s\n\n' "$1"; }
fence() { printf '```\n'; cat; printf '```\n'; }

main() {
  printf '# Environment\n\nCaptured: %s (UTC)\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"

  section "Hardware"
  {
    if have lscpu; then lscpu | grep -E '^(Architecture|Model name|CPU\(s\)|Thread\(s\) per core|Core\(s\) per socket|Socket\(s\)|NUMA node\(s\)|L3 cache)'; fi
    grep -E '^(MemTotal|SwapTotal)' /proc/meminfo 2>/dev/null
  } | fence

  section "GPUs"
  {
    if have lspci; then lspci -nn 2>/dev/null | grep -E "$GPU_CLASS_RE" || echo "no matching PCI devices listed"; else echo "lspci: unavailable"; fi
    if have rocminfo; then rocminfo 2>/dev/null | grep -E '^\s+(Marketing Name:.*(Radeon|Instinct)|Name:\s+gfx)' | sed -E 's/^\s+//' | sort -u; fi
    if have vulkaninfo; then vulkaninfo --summary 2>/dev/null | grep -E '^\s+(deviceName|deviceType|driverName|driverInfo|apiVersion)\s*=' | sed -E 's/^\s+//'; fi
  } | fence

  section "Kernel"
  {
    uname -sr
    uname -m
    [ -r /etc/os-release ] && grep -E '^PRETTY_NAME=' /etc/os-release | tr -d '"'
    [ -r /proc/cmdline ] && echo "cmdline: $(sed -E 's/(^| )(BOOT_IMAGE|root|resume|rootflags|initrd)=[^ ]*//g' /proc/cmdline)"
  } | fence

  section "Drivers and runtimes"
  {
    if [ -r /sys/module/amdgpu/version ]; then echo "amdgpu module: $(cat /sys/module/amdgpu/version)"; fi
    if have modinfo; then modinfo -F version amdgpu 2>/dev/null | sed 's/^/amdgpu modinfo version: /'; fi
    if [ -r "$ROCM_PATH/.info/version" ]; then echo "ROCm: $(cat "$ROCM_PATH/.info/version")"; else echo "ROCm: unavailable"; fi
    if have vulkaninfo; then vulkaninfo 2>/dev/null | grep -m1 -E 'Vulkan Instance Version' | sed -E 's/^\s+//'; fi
    if have dpkg-query; then dpkg-query -W -f='${Package} ${Version}\n' 'mesa-vulkan-drivers' 'libdrm-amdgpu1' 2>/dev/null; fi
    if have python3; then python3 --version 2>&1; fi
  } | fence

  section "Hypervisor"
  {
    if have systemd-detect-virt; then echo "systemd-detect-virt: $(systemd-detect-virt 2>/dev/null || true)"; fi
    if have lscpu; then lscpu | grep -E '^(Hypervisor vendor|Virtualization type)'; fi
  } | fence

  section "Build commits"
  {
    if [ -z "$BUILD_REPOS" ]; then echo "no repositories listed in BUILD_REPOS"; fi
    for pair in $BUILD_REPOS; do
      label="${pair%%=*}"; dir="${pair#*=}"
      if [ -d "$dir" ] && c="$(git -C "$dir" rev-parse HEAD 2>/dev/null)"; then
        dirty=""
        [ -n "$(git -C "$dir" status --porcelain 2>/dev/null | head -n1)" ] && dirty=" (working tree modified)"
        echo "$label: $c$dirty"
      else
        echo "$label: unavailable"
      fi
    done
    [ -n "${EXTRA_NOTES:-}" ] && echo "$EXTRA_NOTES"
  } | fence
}

main | redact
