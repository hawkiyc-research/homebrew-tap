#!/usr/bin/env python3
"""Synchronize reviewed Homebrew casks with stable, public GitHub releases."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "scripts/sources.json"
VERSION = r"(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}"
SHA = r"[0-9a-f]{64}"
MIB = 1024 * 1024
MAX_ZIP = 512 * MIB
MAX_WORKERS = 4  # Conservative cap for public GitHub endpoints.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version_key(version):
    require(re.fullmatch(VERSION, version), "expected a stable major.minor.patch version")
    return tuple(map(int, version.split(".")))


def download(url, output, limit):
    # Keep the read-only token out of arguments, downloads and redirect targets.
    env = os.environ.copy()
    token = env.pop("TAP_READ_TOKEN", "")
    api = url.startswith("https://api.github.com/repos/")
    header = None
    options = [] if api else ["--location", "--max-redirs", "5"]
    if api and token:
        options += ["--header", "@-"]
        header = f"Authorization: Bearer {token}\n".encode("ascii")
    status = "HTTP %{http_code}"
    if api:
        status += " remaining=%header{x-ratelimit-remaining} retry-after=%header{retry-after}"
    result = subprocess.run([
        "curl", "-q", "--fail", "--silent", "--show-error", *options,
        "--proto", "=https", "--proto-redir", "=https",
        "--connect-timeout", "15", "--max-time", "150", "--retry", "2",
        "--retry-max-time", "210", "--max-filesize", str(limit),
        "--user-agent", "hawkiyc-research-tap-sync", "--write-out", status,
        "--output", str(output), url,
    ], input=header, env=env, stdout=subprocess.PIPE, timeout=240)
    response = result.stdout.decode("ascii", errors="replace")
    require(not result.returncode and response.startswith("HTTP 200"),
            f"download failed ({response}, curl exit {result.returncode})")
    require(output.stat().st_size <= limit, "download exceeds size limit")


def metadata(url, directory):
    path = directory / "metadata.json"
    download(url, path, 2 * MIB)
    return json.loads(path.read_bytes())


def verify_signatures(archive, source):
    """Verify the actual code and leaf certificate, never just the declared fingerprint."""
    if sys.platform == "linux":
        if __package__:
            from .verify_macos import verify_archive
        else:
            from verify_macos import verify_archive
        verify_archive(archive, source)
        return
    require(sys.platform == "darwin", "Stein verification requires Linux or macOS")
    with tempfile.TemporaryDirectory() as work:
        dest = Path(work)
        app = dest / source["app"]
        # Extract only the validated bundle. Never follow archive links or
        # restore ownership, special modes or extended attributes.
        for entry in archive.infolist():
            if not entry.filename.startswith(source["app"] + "/"):
                continue
            path = dest / entry.filename
            if entry.is_dir():
                path.mkdir(parents=True, exist_ok=True)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as src, path.open("xb") as output:
                shutil.copyfileobj(src, output, MIB)
            if (entry.external_attr >> 16) & 0o111:
                path.chmod(0o700)
        targets = [(app, source["bundle_id"])]
        if "Contents/MacOS/SteinLogin" in source["required_files"]:
            targets.extend([(app / "Contents/MacOS/SteinLogin", source["bundle_id"] + ".login"),
                            (app / "Contents/Helpers/SteinAskPass.app", source["bundle_id"] + ".askpass")])
        for index, (path, identifier) in enumerate(targets):
            prefix = str(dest / f"leaf-{index}-")
            subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                            f'-R=identifier "{identifier}"', path], check=True, timeout=90)
            subprocess.run(["/usr/bin/codesign", "--display", "--extract-certificates=" + prefix,
                            path], check=True, timeout=30)
            require(hashlib.sha256(Path(prefix + "0").read_bytes()).hexdigest() == source["signer_sha256"],
                    "unexpected signing certificate")


def verify_bundle(path, source, version):
    app = source["app"]
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        require(len(entries) <= 50000 and sum(e.file_size for e in entries) <= 2 * 1024 * MIB,
                "archive exceeds unpacked size or entry limit")
        names = set()
        for entry in entries:
            name = entry.filename
            require(name.startswith((app + "/", "__MACOSX/")) and ".." not in name.split("/")
                    and "\\" not in name and name.casefold() not in names
                    and not stat.S_ISLNK(entry.external_attr >> 16), "unexpected archive path or link")
            names.add(name.casefold())
        plist = archive.getinfo(f"{app}/Contents/Info.plist")
        require(plist.file_size <= MIB, "unexpected Info.plist size")
        info = plistlib.loads(archive.read(plist))
        require(info["CFBundleIdentifier"] == source["bundle_id"], "wrong bundle identifier")
        require(info["CFBundleShortVersionString"] == version, "bundle and tag versions differ")
        require(info["LSMinimumSystemVersion"] == source["minimum_macos"],
                "minimum macOS changed; review the cask")
        if "handoff_protocol" in source:
            versions = info.get("SteinHandoffProtocols")
            require(isinstance(versions, list) and all(type(v) is int and v > 0 for v in versions)
                    and source["handoff_protocol"] in versions, "incompatible handoff protocol")
            require("SteinLabPrefix" not in info and re.fullmatch(SHA, info.get("SteinSignerSHA256", "")),
                    "missing signing metadata or lab build")
            require(info["SteinSignerSHA256"] == source.get("signer_sha256"), "unexpected release signer")
        executable = info["CFBundleExecutable"]
        require(executable == app.removesuffix(".app"), "unexpected main executable")
        for relative in [f"Contents/MacOS/{executable}", *source["required_files"]]:
            entry = archive.getinfo(f"{app}/{relative}")
            require(entry.file_size > 0 and not entry.is_dir(), "empty package component")
            if "/MacOS/" in relative:
                require((entry.external_attr >> 16) & 0o111, "missing executable bit")
                with archive.open(entry) as binary:
                    # Thin, little-endian 64-bit Mach-O, CPU_TYPE_ARM64.
                    require(binary.read(8) == bytes.fromhex("cffaedfe0c000001"),
                            "architecture changed; review the cask")
        require(archive.testzip() is None, "archive failed CRC checks")
        if "handoff_protocol" in source:
            verify_signatures(archive, source)


def read_cask(root, name, source):
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]*", name), "invalid cask name")
    repository = source["repository"]
    require(re.fullmatch(r"hawkiyc-research/[a-zA-Z0-9_.-]+", repository), "unexpected repository")
    asset = source["asset"]
    require(re.fullmatch(r"[A-Za-z0-9._-]+\{version\}[A-Za-z0-9._-]*\.zip", asset),
            "invalid asset template")
    path = root / "Casks" / f"{name}.rb"
    require(path.is_file() and not path.is_symlink(), "expected a regular cask file")
    text = path.read_text(encoding="utf-8")
    prefix = source.get("tag_prefix", "v")
    require(re.fullmatch(r"(?:[a-z0-9]+-)*v", prefix), "unexpected tag prefix")
    template = f"https://github.com/{repository}/releases/download/{prefix}#{{version}}/"
    template += asset.replace("{version}", "#{version}")
    artifact = f'  app "{source["app"]}"'
    if "target" in source:
        artifact += f', target: "{source["target"]}"'
    expected = [f'cask "{name}" do', f'  url "{template}"', artifact]
    if "companion" in source:
        expected.append(f'  depends_on cask: "hawkiyc-research/tap/{source["companion"]}"')
    for line in expected:
        require(text.splitlines().count(line) == 1, "cask and source definition disagree")
    versions = re.findall(rf'^  version "({VERSION})"$', text, re.M)
    hashes = re.findall(rf'^  sha256 "({SHA})"$', text, re.M)
    require(len(versions) == len(hashes) == 1, "expected one pinned version and SHA-256")
    return path, text, versions[0], hashes[0]


def release_for(api, source, directory):
    # The global "latest" release can belong to a different component. Search
    # only the configured stable tag family, including infrequently changed apps.
    if "tag_prefix" not in source:
        return metadata(api + "/releases/latest", directory)
    prefix = source["tag_prefix"]
    pattern = re.compile(re.escape(prefix) + f"({VERSION})")
    for page in range(1, 11):
        rows = metadata(f"{api}/releases?per_page=30&page={page}", directory)
        require(isinstance(rows, list) and len(rows) <= 30, "unexpected release response")
        matches = [row for row in rows if row["draft"] is False and row["prerelease"] is False
                   and pattern.fullmatch(row["tag_name"])]
        if matches:
            return max(matches, key=lambda row: version_key(row["tag_name"][len(prefix):]))
        if len(rows) < 30:
            break
    raise ValueError(f"No stable {prefix} release in the last 300 entries")


def scan_one(root, name, source, verify_current):
    _, _, current, pinned = read_cask(root, name, source)
    repo = source["repository"]
    api = f"https://api.github.com/repos/{repo}"
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        project = metadata(api, directory)
        require(project["id"] == source["repository_id"] and project["full_name"] == repo
                and project["private"] is False, "unexpected repository identity or visibility")
        release = release_for(api, source, directory)
        require(release["draft"] is False and release["prerelease"] is False, "not a stable release")
        tag = release["tag_name"]
        prefix = source.get("tag_prefix", "v")
        require(tag.startswith(prefix), "unexpected release component")
        version = tag[len(prefix):]
        require(version_key(version) >= version_key(current), "refusing a downgrade")
        filename = source["asset"].replace("{version}", version)
        assets = [a for a in release["assets"] if a["name"] == filename]
        require(len(assets) == 1, "expected exactly one matching release asset")
        asset = assets[0]
        url = f"https://github.com/{repo}/releases/download/{tag}/{filename}"
        require(asset["state"] == "uploaded" and asset["browser_download_url"] == url,
                "unexpected asset URL or upload status")
        require(0 < asset["size"] <= MAX_ZIP, "invalid asset size")
        digest = asset["digest"] or ""
        require(re.fullmatch("sha256:" + SHA, digest), "missing GitHub SHA-256")
        checksum = digest.removeprefix("sha256:")
        if version == current:
            require(checksum == pinned, "same version has different bytes; manual review required")
            if not verify_current:
                print(f"{name} {current} is current", file=sys.stderr)
                return None
        path = directory / "archive.zip"
        download(url, path, asset["size"])
        require(path.stat().st_size == asset["size"], "asset size mismatch")
        hasher = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(MIB), b""):
                hasher.update(chunk)
        require(hasher.hexdigest() == checksum, "SHA-256 mismatch")
        verify_bundle(path, source, version)
        print(f"Verified {name} {version} ({checksum})", file=sys.stderr)
        if version != current:
            return {"version": version, "sha256": checksum}
    return None


def worker_count(count):
    requested = int(os.getenv("TAP_SYNC_JOBS", MAX_WORKERS))
    require(requested > 0 and count > 0, "invalid worker limit or empty source list")
    try:
        available = os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    except (OSError, ValueError):
        available = 512 * MIB
    try:
        limit = int(Path("/sys/fs/cgroup/memory.max").read_text())
        used = int(Path("/sys/fs/cgroup/memory.current").read_text())
        available = min(available, max(0, limit - used))
    except (OSError, ValueError):
        pass
    # ZIPs are streamed to disk. Reserve half of free RAM and allow 256 MiB per worker.
    memory_limit = max(1, available // (512 * MIB))
    return min(requested, count, MAX_WORKERS, memory_limit, 2 * (os.cpu_count() or 1))


def groups(sources):
    used = set()
    for name, source in sources.items():
        companion = source.get("companion")
        if companion:
            require(companion in sources and companion != name, "missing companion")
            require(not used.intersection((name, companion)), "ambiguous companion group")
            used.update((name, companion))
            for key in ("repository", "repository_id"):
                require(source[key] == sources[companion][key], "companion must share a repository")
            if "tag_prefix" in source or "tag_prefix" in sources[companion]:
                require(source.get("tag_prefix") and sources[companion].get("tag_prefix") and
                        source["tag_prefix"] != sources[companion]["tag_prefix"],
                        "companion needs a separate tag prefix")
            require(source.get("handoff_protocol") == sources[companion].get("handoff_protocol"),
                    "incompatible protocol configuration")
            require(source.get("signer_sha256") == sources[companion].get("signer_sha256"),
                    "mismatched signer configuration")
            yield (name, companion)


def select_sources(sources, requested):
    require(requested in sources, "unconfigured cask")
    # Legacy groups still share one release. Independent tag families keep
    # the install dependency but scan only the requested component.
    pairs = list(groups(sources))
    for pair in pairs:
        if requested in pair and "tag_prefix" not in sources[requested]:
            return {name: sources[name] for name in pair}
    return {requested: sources[requested]}


def validate_groups(sources, updates):
    if len(sources) == 1:
        return
    for main, helper in groups(sources):
        if "tag_prefix" not in sources[main] and (main in updates or helper in updates):
            require(main in updates and helper in updates, "incomplete paired update")
            require(updates[main]["version"] == updates[helper]["version"], "release versions disagree")
        if main in updates and helper in updates:
            require(updates[main]["sha256"] != updates[helper]["sha256"], "duplicate archive")


def scan(root, sources, verify_current):
    updates = {}
    names = sorted(sources)
    workers = worker_count(len(names))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for start in range(0, len(names), workers):
            batch = names[start:start + workers]
            results = {name: pool.submit(scan_one, root, name, sources[name], verify_current)
                       for name in batch}
            for name, result in results.items():
                try:
                    change = result.result()
                except Exception as error:
                    raise RuntimeError(f"Failed to verify {name}") from error
                if change:
                    updates[name] = change
    validate_groups(sources, updates)
    return updates


def apply(root, sources, updates):
    require(isinstance(updates, dict) and updates.keys() <= sources.keys(), "unknown update target")
    changes = {}
    for name, change in updates.items():
        path, text, current, pinned = read_cask(root, name, sources[name])
        require(set(change) == {"version", "sha256"}, "unexpected update fields")
        version = change["version"]
        checksum = change["sha256"]
        require(version_key(version) > version_key(current), "expected a newer version")
        require(re.fullmatch(SHA, checksum) and checksum != pinned, "invalid or reused checksum")
        text = re.sub(rf'^  version "{re.escape(current)}"$', f'  version "{version}"',
                      text, count=1, flags=re.M)
        changes[path] = re.sub(rf'^  sha256 "{pinned}"$', f'  sha256 "{checksum}"',
                               text, count=1, flags=re.M)
    validate_groups(sources, updates)
    # Validate the full batch before changing any cask.
    for path, text in changes.items():
        path.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("scan")
    check.add_argument("--verify-current", action="store_true")
    check.add_argument("--cask", help="only check this configured cask")
    commands.add_parser("apply", help="read previously verified updates from stdin")
    args = parser.parse_args()
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    if args.command == "scan":
        if args.cask is not None:
            sources = select_sources(sources, args.cask)
        print(json.dumps(scan(ROOT, sources, args.verify_current), sort_keys=True, separators=(",", ":")))
    else:
        apply(ROOT, sources, json.load(sys.stdin))


if __name__ == "__main__":
    main()
