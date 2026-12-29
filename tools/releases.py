"""Build public release manifests from a fixed set of GitHub release assets."""

import hashlib
import json
import re
import subprocess
import tarfile
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path, PurePosixPath

ORIGIN = "https://skyexit.github.io"
STORE = "https://play.google.com/store/apps/details?id=com.notensicht.app"
MAX_BYTES = 950_000_000
# Only these repositories and package conventions can supply downloads.
REPOS = {
    "survivalfriend": "SkyExit/Survival-Friend",
    "skystats": "SkyExit/SkyStats",
    "joefireworks": "SkyExit/JoeFireworks",
    "skys-map-exposer": "SkyStormer1/SkysMapExposer",
    "gradevision": "SkyExit/NotensichtApp",
    "skynotes": "SkyExit/SkyNotes",
    "skyvideograbber": "SkyExit/SkyVideoGrabber",
    "ti-respire": "SkyExit/TI-ReSpire",
}
VERSION = r"\d+(?:\.\d+){1,4}(?:-(?i:alpha|beta|rc|stable|release)\d*(?:\.\d+)*)?"
ARCH = r"(x64|arm64)"
PLUGINS = {"survivalfriend": "SurvivalFriend", "skystats": "SkyStats", "joefireworks": "(?:JoeFireworks|Firework)"}


# Stable endpoints also exist before a project's first release.
DESKTOP = ("windows", "windows-x64", "windows-arm64", "macos", "macos-x64", "macos-arm64",
           "linux", "linux-x64", "linux-arm64")
TARGETS = {
    "gradevision": ("android", "wearos"),
    "skynotes": ("android", *DESKTOP),
    "skyvideograbber": DESKTOP,
    "ti-respire": DESKTOP,
}


def platform_for(slug, name):
    """Match complete names, never an extension alone or a URL from a manifest."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9+._-]{0,149}", name) or ".." in name:
        return None
    n = name.lower()
    if slug in PLUGINS and re.fullmatch(rf"{PLUGINS[slug]}(?:-{VERSION})?\.jar", name, re.I):
        return "minecraft"
    if slug == "skys-map-exposer":
        m = re.fullmatch(rf"skysmapexposer-{VERSION}\+(\d+\.\d+(?:\.\d+)?)\.jar", n)
        if m:
            return f"minecraft-{m[1]}"
    if slug == "skynotes":
        m = re.fullmatch(rf"(app|wear|{slug})(?:-{VERSION})?(?:-android)?(?:-release|-sideload)?\.(apk|aab)", n)
        if m:
            return "wearos" if m[1] == "wear" else "android"
    if slug in ("ti-respire", "skyvideograbber", "skynotes"):
        prefix = rf"{slug}-{VERSION}-"
        m = re.fullmatch(prefix + rf"windows-{ARCH}\.(msi|exe|zip)", n)
        if m:
            return f"windows-{m[1]}"
        m = re.fullmatch(prefix + rf"macos-{ARCH}\.(zip|tar\.gz|dmg)", n)
        if m:
            return f"macos-{m[1]}"
        m = re.fullmatch(prefix + r"(arch|fedora|ubuntu|debian)-(amd64|x86_64|arm64|aarch64)\.(deb|rpm|pkg\.tar\.zst)", n)
        if m:
            arch = "x64" if m[2] in ("amd64", "x86_64") else "arm64"
            return f"linux-{m[1]}-{arch}"
        m = re.fullmatch(prefix + rf"linux-{ARCH}(?:-(arch|debian|ubuntu|fedora)(?:-[0-9.]+)?)?(?:-system-runtime)?\.(tar\.gz|appimage)", n)
        if m:
            distro = f"-{m[2]}" if m[2] else ""
            return f"linux{distro}-{m[1]}"
    return None


def github(endpoint, output=None):
    """gh handles GitHub's signed asset redirects. Never log response bodies or tokens."""
    accept = "application/octet-stream" if output else "application/vnd.github+json"
    proc = subprocess.run(
        ["gh", "api", "--hostname", "github.com", "-H", f"Accept: {accept}", endpoint],
        stdout=output or subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if proc.returncode:
        if not output and b"HTTP 404" in proc.stderr and endpoint.endswith("/releases/latest"):
            # A hidden repository also returns 404. Verify read permission separately.
            github(endpoint.removesuffix("/latest") + "?per_page=1")
            return None
        raise RuntimeError(f"GitHub request failed for {endpoint}. Check access and rate limits.")
    if not output:
        return json.loads(proc.stdout)


def read_latest(slug):
    release = github(f"repos/{REPOS[slug]}/releases/latest")
    if not release or release["draft"] or release["prerelease"]:
        return None
    tag = release["tag_name"]
    version = tag.removeprefix("v")
    if slug == "gradevision":
        version = re.sub(r"-full-release-\d+\.\d+$", "", version)
    if not re.fullmatch(VERSION, version) or len(tag) > 90:
        raise ValueError(f"{slug}: unexpected version tag")
    date = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))
    selected = []
    seen = set()
    for item in ([] if slug == "gradevision" else release["assets"]):
        name = item["name"]
        platform = platform_for(slug, name)
        if not platform:
            print(f"{slug}: skipped an unapproved attachment")
            continue
        if item["state"] != "uploaded" or not 0 < item["size"] <= MAX_BYTES:
            raise ValueError(f"{slug}: incomplete or oversized asset")
        if type(item["id"]) is not int or item["id"] <= 0 or name.lower() in seen:
            raise ValueError(f"{slug}: invalid or duplicate asset")
        seen.add(name.lower())
        selected.append(dict(name=name, platform=platform, size=item["size"],
                             id=item["id"], digest=item.get("digest")))
    print(f"{slug}: {version}, {len(selected)} packages")
    return dict(tag=tag, version=version, publishedAt=date.isoformat(), assets=selected)


# Extra protection against accidentally packaged projects, source maps and signing material.
SOURCE = re.compile(
    r"(?i)(?:^|/)(?:\.git[^/]*|\.env[^/]*|src|sources?|node_modules|gradlew|CMakeLists\.txt|Cargo\.toml|"
    r"[^/]+\.(?:java|kt|kts|cpp|cc|c|h|hpp|cs|rs|go|swift|py|js|ts|tsx|jsx|vue|svelte|map|pdb|"
    r"keystore|jks|pem|p12|pfx|key|zip|tgz|rar|7z|tar|tar\.gz))(?:/|$)"
)


def check_entries(names, extension):
    binary = False
    for name in names:
        path = PurePosixPath(name)
        if "\\" in name or ":" in name or path.is_absolute() or ".." in path.parts or SOURCE.search(name.rstrip("/")):
            raise ValueError("Unsafe path or potential source in release package")
        lower = name.lower()
        if extension == ".jar":
            binary |= lower.endswith(".class")
        elif extension in (".apk", ".aab"):
            binary |= lower.endswith(".dex")
        else:
            binary |= lower.endswith((".exe", ".dll", ".so", ".dylib")) or path.name.lower() in REPOS
    if not binary:
        raise ValueError("No matching binary in package")


def check_package(path):
    suffix = path.suffix.lower()
    if suffix in (".zip", ".jar", ".apk", ".aab"):
        with zipfile.ZipFile(path) as archive:
            if any(i.flag_bits & 1 or i.external_attr >> 28 == 10 for i in archive.infolist()):
                raise ValueError("Encrypted or linked ZIP entry")
            check_entries(archive.namelist(), suffix)
    elif suffix in (".gz", ".zst"):
        with tarfile.open(path, "r|*") as archive:
            check_entries((i.name for i in archive), suffix)
    else:
        magic = {".msi": b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", ".exe": b"MZ",
                 ".deb": b"!<arch>\ndebian-binary", ".rpm": b"\xed\xab\xee\xdb",
                 ".appimage": b"\x7fELF", ".dmg": b"koly"}
        with path.open("rb") as file:
            if suffix == ".dmg":
                file.seek(-512, 2)
            if not file.read(32).startswith(magic[suffix]):
                raise ValueError("Unexpected package format")


def download(root, slug, item):
    relative = Path("downloads", slug, str(item["id"]), item["name"])
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as out:
        github(f"repos/{REPOS[slug]}/releases/assets/{item['id']}", out)
    with path.open("rb") as src:
        sha = hashlib.file_digest(src, "sha256").hexdigest()
    if path.stat().st_size != item["size"] or item["digest"] not in (None, "sha256:" + sha):
        raise ValueError(f"{slug}: invalid release size or digest")
    check_package(path)
    return dict(name=item["name"], platform=item["platform"], size=item["size"],
                url=f"{ORIGIN}/{relative.as_posix()}", sha256=sha)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def publish(root, slug, release, unavailable=False):
    base = root / "api" / "v1" / slug
    info = dict(project=slug, version=None, tag=None, publishedAt=None,
                status="unavailable" if unavailable else "no-release")
    files = []
    if release:
        info.update(version=release["version"], tag=release["tag"], publishedAt=release["publishedAt"],
                    status="published")
        files = [download(root, slug, item) for item in release["assets"]]
        files.sort(key=lambda i: (i["platform"], i["name"].endswith(".aab"), i["name"]))
    latest = dict(**info, files=files)
    if slug == "gradevision":
        latest["storeUrl"] = STORE
    if files:
        checksums = Path("downloads", slug, "SHA256SUMS.txt")
        (root / checksums).write_text("".join(f"{f['sha256']}  {f['name']}\n" for f in files), encoding="utf-8")
        latest["checksumsUrl"] = f"{ORIGIN}/{checksums.as_posix()}"
    save_json(base / "latest.json", latest)
    by_target = defaultdict(list, {key: [] for key in TARGETS.get(slug, ("minecraft",))})
    for file in files:
        target = file["platform"]
        by_target[target].append(file)
        if "-" in target:
            by_target[target.split("-")[0]].append(file)
            if target.startswith("linux-") and target.count("-") == 2:
                by_target["linux-" + target.split("-")[-1]].append(file)
    for target, options in by_target.items():
        direct = [f for f in options if not f["name"].lower().endswith(".aab")]
        default = direct[0] if len(direct) == 1 else {}
        result = dict(latest, platform=target, files=options,
                      downloadUrl=default.get("url"), sha256=default.get("sha256"))
        if release and not options and slug != "gradevision":
            result.update(status="no-package", version=None, tag=None, publishedAt=None)
        save_json(base / f"{target}.json", result)
    return latest
