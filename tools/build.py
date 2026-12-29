"""Build a complete Pages artifact. Run from the repository root with Python 3.14."""

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
from pathlib import Path

import pages
import releases

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
STATIC = (".nojekyll", "robots.txt", "styles.css", "theme.js", "app.js", "GradeVision/index.html",
          "assets/dm-sans.woff2", "assets/dm-sans-license.txt", "assets/day.webp", "assets/night.webp",
          "assets/projects.svg", "assets/ui.svg", "assets/skyexit.svg")


def current(fingerprint):
    try:
        # Never pass GitHub credentials to the public site.
        with urllib.request.urlopen(f"{releases.ORIGIN}/api/v1/sync.json", timeout=10) as response:
            return json.loads(response.read(256)).get("fingerprint") == fingerprint
    except (OSError, ValueError):
        return False


def generate(folder, sources, offline):
    total = sum(item["size"] for source in sources.values() if source for item in source["assets"])
    if total > releases.MAX_BYTES:
        raise ValueError("Release packages exceed the Pages budget")
    for name in STATIC:
        destination = folder / name
        destination.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / name, destination)
    manifests = {slug: releases.publish(folder, slug, source, unavailable=offline)
                 for slug, source in sources.items()}
    pages.render(folder, manifests)
    total = sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())
    if total > releases.MAX_BYTES:
        raise ValueError("Site exceeds the Pages budget")
    print(f"Built {len(manifests)} projects, {total:,} bytes")


def build(live, scheduled):
    if live and os.getenv("GITHUB_ACTIONS") and not os.getenv("GH_TOKEN"):
        raise RuntimeError("Set the RELEASES_READ_TOKEN Actions secret before publishing.")
    sources = {slug: releases.read_latest(slug) if live else None for slug in releases.REPOS}
    state = json.dumps([os.getenv("GITHUB_SHA"), sources], sort_keys=True)
    fingerprint = hashlib.sha256(state.encode()).hexdigest()
    if scheduled and current(fingerprint):
        print("No changes to releases or site.")
        return
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        staging = Path(temp) / "site"
        generate(staging, sources, not live)
        if live:
            releases.save_json(staging / "api/v1/sync.json", dict(fingerprint=fingerprint))
        if OUT.is_symlink() or OUT.is_junction() or OUT.resolve() != ROOT / "_site":
            raise ValueError("Expected a local _site directory")
        if OUT.exists():
            if not (OUT / ".nojekyll").is_file():
                raise ValueError("Refusing to overwrite an unrelated _site directory")
            shutil.rmtree(OUT)
        staging.rename(OUT)
    if os.getenv("GITHUB_ACTIONS") and os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print("deploy=true", file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Fetch release assets via authenticated gh")
    args = parser.parse_args()
    build(args.live, args.live and os.getenv("GITHUB_EVENT_NAME") == "schedule")
