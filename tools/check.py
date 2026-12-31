#!/usr/bin/env python3
"""Check the repository. Fails closed: exit 0 only if every check passes; every failure prints path:line: reason.

    python3 tools/check.py

Checks: scrub scan of every file and of the text inside every .gz file (private paths, private IPv4 and IPv6
addresses, emails, ids, pattern files); text only; no symbolic links; entry folder names; front matter; headings; relative links; results.jsonl; INDEX.md current.
Python 3 standard library only.
"""
import gzip
import ipaddress
import json
import os
import re
import subprocess
import sys
import zlib
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import index  # noqa: E402  (shares the front-matter parser with the index writer)

ERRORS = []
BINARY_OK = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".gz", ".zip"}
PATTERN_FILES = ("tools/scrub-patterns.txt", "tools/scrub-patterns.local.txt")
REQUIRED = ["README.md", "CONTRIBUTING.md", "AGENTS.md", "FINDINGS.md", "INDEX.md", "method/README.md",
            "tools/scrub-patterns.txt", "tools/index.py"]
# Character classes keep this file from matching its own patterns.
BUILTIN = [(re.compile(p), why) for p, why in [
    (r"/[h]ome/|/[U]sers/|/[r]oot/|C:\\[U]sers\\|(?<![\w.)\]])~/", "home-directory path"),
    (r"/[m]nt/|/[m]edia/|/[s]rv/|/[t]mp/|/[v]ar/|/[d]ata/", "absolute local path"),
    (r"[\w.%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}", "email address"),
    (r"\b(?:wf|agent|session)[_-][0-9a-f]{6,}", "session or agent id"),
]]
# IPv6 candidates: a whole run of hex digits and colons with at least two colons; ipaddress decides if it is one.
IPV6 = re.compile(r"(?<![0-9A-Za-z:.])([0-9A-Fa-f]{0,4}(?::[0-9A-Fa-f]{0,4}){2,7})(?![0-9A-Za-z:]|\.\d)")
# The same right after a label and a colon with no space between them (`addr:` then the address).
IPV6_LABELLED = re.compile(r"(?<=[0-9A-Za-z_]:)([0-9A-Fa-f]{0,4}(?::[0-9A-Fa-f]{0,4}){2,7})(?![0-9A-Za-z:]|\.\d)")
# Repo-relative paths of .gz files whose content may be non-text; every other .gz must hold UTF-8 text.
GZ_BINARY_OK = set()
IPV4 = re.compile(r"(?<![\d.])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?![\d]|\.\d)")
ENTRY_RE = re.compile(r"^(\d{4})-[a-z0-9-]+$")
REQUIRED_FM = ("title", "date", "outcome", "hardware", "tags", "summary")
OUTCOMES = {"worked", "partial", "failed", "unresolved"}
SECTIONS = ["Takeaway", "Setup", "Results", "Sources"]
UNIT_KEY = re.compile(r"(^|_)(kb|kib|mb|mib|gb|bytes?)(_|$)|(?-i:[a-z](KB|KiB|MB|MiB|GB)$)", re.I)


def all_keys(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield str(k)
            yield from all_keys(v)
    elif isinstance(o, list):
        for v in o:
            yield from all_keys(v)
LINK_RE = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def err(where, line, msg):
    ERRORS.append("%s:%s: %s" % (where, line if line else 0, msg))


def rel(p):
    return Path(p).relative_to(ROOT).as_posix()


def private_ip(m):
    a, b, c, d = (int(x) for x in m.groups())
    return max(a, b, c, d) <= 255 and (a in (10, 127) or (a == 172 and 16 <= b <= 31) or (a == 192 and b == 168)
                                       or (a == 169 and b == 254) or (a == 100 and 64 <= b <= 127))


def private_ipv6(m):
    """True for a valid IPv6 host address: private, link-local or global unicast; not loopback or unspecified.
    Reserved ranges are skipped, so code such as `A::f` (a reserved address if read as IPv6) does not count."""
    try:
        a = ipaddress.IPv6Address(m.group(1))
    except ValueError:
        return False
    if a.is_unspecified or a.is_loopback:
        return False
    return a.is_private or a.is_link_local or a.is_site_local or not a.is_reserved


def has_ipv6(text):
    return any(private_ipv6(m) for rx in (IPV6, IPV6_LABELLED) for m in rx.finditer(text))


def load_patterns():
    pats = []
    for name in PATTERN_FILES:
        p = ROOT / name
        if not p.is_file():
            if name.endswith("scrub-patterns.txt"):
                err(name, 0, "missing; the scrub scan cannot run")
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if line and not line.startswith("#"):
                try:
                    pats.append((line, re.compile(line[3:] if line.startswith("re:") else re.escape(line), re.I), name))
                except re.error as e:
                    err(name, n, "bad pattern: %s" % e)
    return pats


def walk():
    """Yield every non-.git file path; report symlinks (files and directories) without following them."""
    for dirpath, dirs, files in os.walk(ROOT, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not (dirpath == str(ROOT) and d == ".git"))
        for name in sorted(dirs + files):
            if os.path.islink(os.path.join(dirpath, name)):
                err(rel(os.path.join(dirpath, name)), 0, "symbolic link")
        for f in sorted(files):
            if not os.path.islink(os.path.join(dirpath, f)):
                yield Path(dirpath, f)


def scan_text(where, text, pats, name):
    for n, line in enumerate(text.splitlines(), 1):
        for rx, why in BUILTIN:
            if rx.search(line):
                err(where, n, "scrub: " + why)
        if any(private_ip(m) for m in IPV4.finditer(line)):
            err(where, n, "scrub: private IPv4 address")
        if has_ipv6(line):
            err(where, n, "scrub: IPv6 address")
        for label, rx, src in pats:
            if src == name:  # a pattern file always matches its own patterns
                continue
            if rx.search(line):
                err(where, n, "scrub: forbidden pattern %s" % label)


def gzip_header_fields(data):
    """Return (label, text) for the optional FEXTRA, FNAME and FCOMMENT fields of every member of a gzip file.
    Raises ValueError if a header cannot be parsed."""
    out = []
    member = 0
    while data:
        member += 1
        if len(data) < 18 or data[0] != 0x1F or data[1] != 0x8B or data[2] != 8:
            raise ValueError("member %d has no valid gzip header" % member)
        flg = data[3]
        pos = 10
        if flg & 4:
            xlen = int.from_bytes(data[pos:pos + 2], "little")
            out.append(("member %d extra field" % member, data[pos + 2:pos + 2 + xlen].decode("latin-1")))
            pos += 2 + xlen
        for bit, label in ((8, "file name"), (16, "comment")):
            if flg & bit:
                end = data.index(b"\0", pos)
                out.append(("member %d %s" % (member, label), data[pos:end].decode("latin-1")))
                pos = end + 1
        if flg & 2:
            pos += 2
        d = zlib.decompressobj(-15)
        d.decompress(data[pos:])
        if not d.eof:
            raise ValueError("member %d is truncated" % member)
        data = d.unused_data[8:]
        if data.strip(b"\0") == b"":
            break
    return out


def scrub(files):
    pats = load_patterns()
    scanned = 0
    for p in files:
        name = rel(p)
        if name != PATTERN_FILES[1]:  # the git-ignored local list holds private strings by design
            for rx, why in BUILTIN:
                if rx.search(name):
                    err(name, 0, "scrub (file name): " + why)
            if any(private_ip(m) for m in IPV4.finditer(name)):
                err(name, 0, "scrub (file name): private IPv4 address")
            if has_ipv6(name):
                err(name, 0, "scrub (file name): IPv6 address")
            for label, rx, src in pats:
                if rx.search(name):
                    err(name, 0, "scrub (file name): forbidden pattern %s" % label)
        try:
            data = p.read_bytes()
        except OSError as e:
            err(name, 0, "unreadable: %s" % e)
            continue
        if p.suffix.lower() == ".gz":
            try:
                inner = gzip.decompress(data)
            except (OSError, EOFError, gzip.BadGzipFile) as e:
                err(name, 0, "gzip file that cannot be decompressed: %s" % e)
                continue
            try:
                text = inner.replace(b"\0", b"\n").decode("utf-8")
            except UnicodeDecodeError:
                if name in GZ_BINARY_OK:
                    print("HUMAN READ NEEDED (gzip content is not text, allowlisted): %s" % name)
                else:
                    err(name, 0, "gzip content is not UTF-8 text and the file is not in GZ_BINARY_OK")
                continue
            try:
                header_fields = gzip_header_fields(data)
            except (ValueError, IndexError, zlib.error) as e:
                err(name, 0, "gzip header that cannot be read: %s" % e)
                continue
            for label, htext in header_fields:
                for rx, why in BUILTIN:
                    if rx.search(htext):
                        err(name, 0, "scrub (gzip header %s): %s" % (label, why))
                if any(private_ip(m) for m in IPV4.finditer(htext)):
                    err(name, 0, "scrub (gzip header %s): private IPv4 address" % label)
                if has_ipv6(htext):
                    err(name, 0, "scrub (gzip header %s): IPv6 address" % label)
                for plabel, rx, src in pats:
                    if rx.search(htext):
                        err(name, 0, "scrub (gzip header %s): forbidden pattern %s" % (label, plabel))
            scanned += 1
            scan_text(name + " (gzip content)", text, pats, name)
            continue
        try:
            text = data.replace(b"\0", b"\n").decode("utf-8")
        except UnicodeDecodeError:
            if p.suffix.lower() in BINARY_OK:
                print("HUMAN READ NEEDED (binary allowlisted): %s" % name)
            else:
                err(name, 0, "not valid UTF-8 text and not an allowlisted image or archive")
            continue
        scanned += 1
        if name == PATTERN_FILES[1]:
            continue
        scan_text(name, text, pats, name)
    if scanned == 0:
        err("repository", 0, "zero files scanned")


def prose_lines(text):
    """Yield (line number, line) outside fenced blocks, with inline code removed."""
    fenced = False
    for n, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced:
            yield n, re.sub(r"`[^`]*`", "", line)


def check_links(p):
    name = rel(p)
    for n, line in prose_lines(p.read_text(encoding="utf-8")):
        for m in LINK_RE.finditer(line):
            t = m.group(1)
            if re.match(r"^([a-z][a-z0-9+.-]*:|#)", t, re.I):
                continue
            t = unquote(t.split("#")[0].split("?")[0])
            dest = (p.parent / t).resolve() if t and not t.startswith("/") else None
            if dest is None or ROOT not in dest.parents and dest != ROOT or not dest.exists():
                err(name, n, "broken relative link: %s" % m.group(1))


def check_entry(d):
    name = "entries/" + d.name
    readme = d / "README.md"
    if not readme.is_file():
        err(name + "/README.md", 0, "entry README.md does not exist (an entry cannot be skipped)")
        return
    text = readme.read_text(encoding="utf-8")
    fm = index.parse_front_matter(text)
    if fm is None:
        err(name + "/README.md", 1, "front matter missing or unparseable")
        return
    for f in REQUIRED_FM:
        if not fm.get(f):
            err(name + "/README.md", 1, "front matter field '%s' missing or empty" % f)
    if fm.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fm["date"]):
        err(name + "/README.md", 1, "date must be YYYY-MM-DD")
    if fm.get("outcome") and fm["outcome"] not in OUTCOMES:
        err(name + "/README.md", 1, "outcome must be one of %s" % sorted(OUTCOMES))
    for h in index.as_list(fm.get("hardware")):
        if not (ROOT / "hardware" / (h + ".md")).is_file():
            err(name + "/README.md", 1, "hardware '%s' has no hardware/%s.md" % (h, h))
    heads, fenced, conf = {}, False, None
    for n, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            heads.setdefault(line[3:].strip(), n)
            cur = line[3:].strip()
        elif not fenced and line.startswith("Confidence:") and heads and cur == "Takeaway":
            conf = n
    missing = [s for s in SECTIONS if s not in heads]
    for s in missing:
        err(name + "/README.md", 0, "missing heading '## %s'" % s)
    if not missing and [heads[s] for s in SECTIONS] != sorted(heads[s] for s in SECTIONS):
        err(name + "/README.md", 0, "headings must be in the order %s" % ", ".join(SECTIONS))
    if "Takeaway" in heads and conf is None:
        err(name + "/README.md", heads["Takeaway"], "no line starting 'Confidence:' inside Takeaway")


def check_jsonl(p, number):
    name = rel(p)
    lines = p.read_text(encoding="utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines:
        err(name, 0, "no rows")
    for n, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except ValueError as e:
            err(name, n, "unparseable line: %s" % e)
            continue
        if not isinstance(row, dict):
            err(name, n, "line is not a JSON object")
            continue
        if row.get("entry") != number:
            err(name, n, "entry is %r, expected %r" % (row.get("entry"), number))
        for k in all_keys(row):
            if UNIT_KEY.search(k) and not k.startswith("disk_"):
                err(name, n, "key '%s' not in GiB (use _gib)" % k)


def main():
    files = list(walk())
    scrub(files)
    for r in REQUIRED:
        if not (ROOT / r).is_file():
            err(r, 0, "required file missing")
    seen = {}
    base = ROOT / "entries"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        m = ENTRY_RE.match(d.name)
        if not m or not d.is_dir() or d.is_symlink():
            err("entries/" + d.name, 0, "not an entry folder named <NNNN>-<slug>")
            continue
        if m.group(1) in seen:
            err("entries/" + d.name, 0, "number %s already used by %s" % (m.group(1), seen[m.group(1)]))
        seen[m.group(1)] = d.name
        check_entry(d)
        for j in sorted(d.rglob("results.jsonl")):
            if not j.is_symlink():
                check_jsonl(j, m.group(1))
    if not seen:
        err("entries", 0, "no entries found")
    linked = [ROOT / f for f in ("README.md", "FINDINGS.md", "INDEX.md", "CONTRIBUTING.md", "method/README.md")]
    linked += [p for p in sorted((ROOT / "findings").glob("*.md"))]
    linked += [p for p in sorted(base.glob("*/README.md")) + sorted(base.glob("*/procedure.md"))
               + sorted((ROOT / "hardware").glob("*.md")) if not p.is_symlink()]
    for p in linked:
        if p.is_file() and not p.is_symlink():
            check_links(p)
    r = subprocess.run([sys.executable, "-B", str(HERE / "index.py"), "--check"], capture_output=True, text=True)
    if r.returncode != 0:
        err("INDEX.md", 0, (r.stderr.strip() or "index.py --check failed").splitlines()[0])
    for e in ERRORS:
        print(e)
    print("check.py: %s (%d errors)" % ("FAIL" if ERRORS else "ok", len(ERRORS)))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # fail closed: any crash is a failure
        print("check.py: internal error: %r" % e)
        sys.exit(1)
