"""Discover Homebrew packages and collect public, version-specific metadata."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote, urlsplit

from .sync_casks import SOURCES, groups, metadata, require, worker_count

TAP = "hawkiyc-research/tap"
REPO = "https://github.com/hawkiyc-research/homebrew-tap"
TYPES = {"cask": ("Casks", "casks", "token"), "formula": ("Formula", "formulae", "name")}
BATCH_SIZE = 32
PROJECT = r"[a-zA-Z0-9_-]+/(?!\.{1,2}(?:/|$))[a-zA-Z0-9_.-]+"


@dataclass(frozen=True)
class Package:
    kind: str
    slug: str
    source: str
    title: str
    desc: str
    version: str
    homepage: str
    requirements: tuple
    caveats: str
    project: str
    tag: str
    disabled: bool
    deprecated: bool
    components: tuple = ()

    @property
    def path(self):
        return f"{self.kind}/{self.slug}"

    def command(self, verb):
        lines = []
        names = self.components or (self.slug,)
        if self.components and verb in ("install", "upgrade"):
            companion, main = self.components
            lines.append(f"brew trust --cask {TAP}/{companion}")
            if verb == "install":
                names = (main,)
        if verb == "upgrade":
            lines.append("brew update")
        elif verb == "uninstall":
            names = reversed(names)
        head = " --HEAD" if self.version == "HEAD" and verb == "install" else ""
        lines.append(f"brew {verb} --{self.kind}{head} " + " ".join(f"{TAP}/{name}" for name in names))
        return "\n".join(lines)


def discover(root, kind):
    directory = root / TYPES[kind][0]
    require(not directory.is_symlink(), "unexpected directory link")
    recipes = {}
    for path in sorted(directory.rglob("*.rb")):
        slug = path.stem
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root.resolve()),
                "expected a regular package definition")
        require(re.fullmatch(r"[a-z0-9+][a-z0-9@+._-]*", slug), f"unsafe package name: {slug}")
        require(slug not in recipes, f"duplicate {kind}: {slug}")
        recipes[slug] = path
    return recipes


def web_url(value):
    try:
        parts = urlsplit(value)
        if (parts.scheme in ("https", "http") and parts.hostname and not parts.username
                and not re.search(r"[\s\\\x00-\x1f]", value)):
            return value
    except ValueError:
        pass
    return ""


def github_source(url, homepage):
    # Only use a release date when we can identify the exact tag in the recipe.
    asset = re.fullmatch(rf"https://github.com/({PROJECT})/releases/download/([^/?#]+)/.+", url)
    archive = re.fullmatch(rf"https://github.com/({PROJECT})/archive/(?:refs/tags/)?([^/?#]+)"
                           r"(?:\.tar\.gz|\.zip)", url)
    source = asset or archive
    if source:
        tag = unquote(source[2])
        if re.fullmatch(r"[a-zA-Z0-9_+.-]+", tag) and tag not in (".", ".."):
            return source[1], tag
    repo = re.match(rf"https://github.com/({PROJECT})(?:/|$)", homepage)
    return (repo[1].removesuffix(".git"), "") if repo else ("", "")


def requirements(kind, data):
    if kind == "cask":
        deps = data.get("depends_on") or {}
        os_versions = deps.get("macos") or {}
        labels = [f"macOS {op.replace('>=', '≥').replace('<=', '≤')} {', '.join(versions)}"
                  for op, versions in os_versions.items()]
        for arch in deps.get("arch") or []:
            labels.append({"arm": "Apple silicon", "intel": "Intel"}.get(arch["type"], arch["type"]))
        return tuple(labels)
    labels = []
    for row in data.get("requirements") or []:
        if row.get("specs") and "stable" not in row["specs"]:
            continue
        name = {"macos": "macOS", "linux": "Linux", "xcode": "Xcode"}.get(row["name"], row["name"])
        labels.append(" ".join(str(v) for v in (name, row.get("version")) if v))
    return tuple(labels)


def package(kind, slug, source, data):
    if kind == "cask":
        title = (data.get("name") or [slug])[0]
        version = data["version"]
        url = data.get("url")
    else:
        title = slug
        version = data["versions"].get("stable") or ("HEAD" if data["versions"].get("head") else "")
        if data.get("revision") and version != "HEAD":
            version += "_" + str(data["revision"])
        url = (data.get("urls", {}).get("stable") or {}).get("url")
    require(version and title, f"missing package version or name: {slug}")
    homepage = web_url(data.get("homepage") or "")
    project, tag = github_source(url or "", homepage)
    return Package(kind, slug, source, title, data.get("desc") or "", version, homepage,
                   requirements(kind, data), (data.get("caveats") or "").strip(), project, tag,
                   bool(data.get("disabled")), bool(data.get("deprecated")))


def collect(root):
    # Homebrew shares mutable tap/API caches. Ask it for a bounded batch in each invocation.
    env = {**os.environ, "HOMEBREW_NO_AUTO_UPDATE": "1", "HOMEBREW_NO_ANALYTICS": "1"}
    env.pop("TAP_READ_TOKEN", None)
    packages = []
    for kind, (_, key, field) in TYPES.items():
        recipes = discover(root, kind)
        slugs = list(recipes)
        for start in range(0, len(slugs), BATCH_SIZE):
            pending = set(slugs[start:start + BATCH_SIZE])
            names = [f"{TAP}/{slug}" for slug in sorted(pending)]
            raw = subprocess.check_output(["brew", "info", "--json=v2", "--" + kind, *names],
                                          timeout=180, env=env)
            for row in json.loads(raw)[key]:
                slug = row[field]
                require(slug in pending and row["tap"] == TAP, "foreign or duplicated package")
                pending.remove(slug)
                path = recipes[slug]
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                require(row["ruby_source_checksum"]["sha256"] == digest,
                        f"Homebrew loaded a different definition of {slug}")
                packages.append(package(kind, slug, path.relative_to(root).as_posix(), row))
            require(not pending, f"Homebrew did not resolve {sorted(pending)}")
    # Discovery remains independent of the sync allowlist. Only pair two
    # discovered casks which explicitly share an install command in the manifest.
    if SOURCES.is_file():
        casks = {p.slug for p in packages if p.kind == "cask"}
        pairs = {}
        for main, companion in groups(json.loads(SOURCES.read_text(encoding="utf-8"))):
            if {main, companion} <= casks:
                pairs[main] = pairs[companion] = (companion, main)
        packages = [replace(p, components=pairs[p.slug]) if p.kind == "cask" and p.slug in pairs
                    else p for p in packages]
    return sorted(packages, key=lambda p: (p.title.casefold(), p.path))


def release_date(project, tag):
    url = f"https://api.github.com/repos/{project}/releases/tags/{quote(tag, safe='')}"
    with tempfile.TemporaryDirectory() as tmp:
        try:
            release = metadata(url, Path(tmp))
            if release["tag_name"] == tag and not release["draft"] and release.get("published_at"):
                return datetime.fromisoformat(release["published_at"].replace("Z", "+00:00")).date().isoformat()
        except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as error:
            # A source archive may have no release. Never substitute a newer version's date.
            print(f"Release date unavailable for {project} {tag}: {error}", file=sys.stderr)
    return ""


def release_dates(packages):
    targets = sorted({(p.project, p.tag) for p in packages if p.project and p.tag})
    dates = {}
    if targets:
        workers = worker_count(len(targets))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for start in range(0, len(targets), workers):
                batch = targets[start:start + workers]
                jobs = {key: pool.submit(release_date, *key) for key in batch}
                dates.update((key, job.result()) for key, job in jobs.items())
    return dates
