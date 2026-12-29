import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build
import projects
import releases


def asset(name, data, asset_id=12):
    return dict(name=name, state="uploaded", id=asset_id, size=len(data),
                digest="sha256:" + hashlib.sha256(data).hexdigest(),
                browser_download_url="https://private.example/download")


def release(*assets):
    return dict(tag_name="v1.2.3", published_at="2026-03-01T10:00:00Z", draft=False,
                prerelease=False, body="PRIVATE-NOTES", author={"login": "PRIVATE-USER"},
                zipball_url="https://private.example/source.zip", assets=assets)


def jar(*names):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in names:
            archive.writestr(name, "test")
    return buffer.getvalue()


class SiteTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def json(self, name):
        return json.loads((self.root / f"api/v1/{name}.json").read_text(encoding="utf-8"))

    def test_artifact(self):
        build.generate(self.root, {key: None for key in releases.REPOS}, True)
        self.assertEqual(set(releases.REPOS), set(projects.SOFTWARE))
        self.assertEqual(len(ElementTree.parse(self.root / "sitemap.xml").getroot()), 18)
        for lang in ("", "en"):
            home = (self.root / lang / "index.html").read_text(encoding="utf-8")
            self.assertEqual(home.count("data-project="), 11)
            for slug in projects.SOFTWARE:
                self.assertIn(f"/projects/{slug}/", home)
                self.assertTrue((self.root / lang / "projects" / slug / "index.html").exists())
            for _, href, _ in projects.WEB.values():
                self.assertIn(href, home)
        self.assertEqual(self.json("ti-respire/latest")["status"], "unavailable")
        self.assertFalse(any(f.suffix in (".py", ".yml", ".md") for f in self.root.rglob("*")))
        self.assertFalse((self.root / ".git").exists())
        self.assertTrue((self.root / "GradeVision/index.html").exists())
        for svg in (self.root / "assets").glob("*.svg"):
            ElementTree.parse(svg)

    def test_missing_and_unpublished(self):
        for state in (dict(prerelease=True), dict(draft=True)):
            with patch.object(releases, "github", return_value=release() | state):
                self.assertIsNone(releases.read_latest("skynotes"))
        releases.publish(self.root, "skynotes", None)
        response = self.json("skynotes/android")
        self.assertEqual(response["status"], "no-release")
        self.assertIsNone(response["downloadUrl"])
        self.assertIsNone(response["version"])

    def test_private_404_does_not_hide_configuration_error(self):
        from subprocess import CompletedProcess
        error = CompletedProcess([], 1, stderr=b"gh: Not Found (HTTP 404)")
        with patch("subprocess.run", return_value=error) as run:
            with self.assertRaises(RuntimeError):
                releases.read_latest("skynotes")
            self.assertEqual(run.call_count, 2)

    def test_gradevision_store_only(self):
        data = release(*(asset(filename, b"private") for filename in
                         ["app-release.apk", "app-release.aab", "wear-release.apk", "wear-release.aab"]))
        data["tag_name"] = "v3.0.17.8-full-release-1234567.1"
        with patch.object(releases, "github", return_value=data) as api:
            source = releases.read_latest("gradevision")
            releases.publish(self.root, "gradevision", source)
            api.assert_called_once()
        for target in ("latest", "android", "wearos"):
            info = self.json("gradevision/" + target)
            self.assertEqual(info["version"], "3.0.17.8")
            self.assertEqual(info["storeUrl"], releases.STORE)
            self.assertIsNone(info.get("downloadUrl"))
            self.assertEqual(info["files"], [])
        self.assertFalse((self.root / "downloads").exists())

    def test_allowlist(self):
        match = releases.platform_for
        for name in ("../SkyStats.jar", "SkyStats-1.2-sources.jar", "SkyStats-1.2-src.jar",
                     "source.zip", "SkyStats.html", "SkyStats.jar.js", "SkyStats.java", "SkyStats%2f.jar"):
            self.assertIsNone(match("skystats", name))
        self.assertIsNone(match("gradevision", "app-release.apk"))
        self.assertIsNone(match("ti-respire", "TI-ReSpire-1.0.0-source-windows-arm64.zip"))
        self.assertEqual(match("skynotes", "app-release.apk"), "android")
        self.assertEqual(match("joefireworks", "Firework-0.4.2-BETA.jar"), "minecraft")
        self.assertEqual(match("ti-respire", "TI-ReSpire-0.7.1-BETA-arch-x86_64.pkg.tar.zst"), "linux-arch-x64")
        self.assertEqual(match("skyvideograbber", "SkyVideoGrabber-1.0.0-linux-arm64-ubuntu-26.04-system-runtime.tar.gz"),
                         "linux-ubuntu-arm64")
        self.assertEqual(match("skys-map-exposer", "skysmapexposer-1.12.4+26.3.jar"), "minecraft-26.3")

    def test_source_in_archive(self):
        path = self.root / "SkyStats.jar"
        for name in ("x/a.java", "src/config", "foo/.git/config", ".env", "private.key", "x.map",
                     "src.zip", "leak.JS", "../bad", "sub/file.kt"):
            path.write_bytes(jar("example.class", name))
            with self.assertRaises(ValueError, msg=name):
                releases.check_package(path)
        path.write_bytes(jar("readme.txt"))
        with self.assertRaises(ValueError):
            releases.check_package(path)

    def test_manifest_and_download(self):
        binary = jar("plugin/main.class")
        entry = asset("SkyStats.jar", binary)
        data = release(entry, asset("source.tar.gz", b"private", 13))
        with patch.object(releases, "github", return_value=data):
            source = releases.read_latest("skystats")
        self.assertEqual(len(source["assets"]), 1)
        def download(endpoint, out):
            self.assertEqual(endpoint, "repos/SkyExit/SkyStats/releases/assets/12")
            out.write(binary)
        with patch.object(releases, "github", download):
            releases.publish(self.root, "skystats", source)
        response = self.json("skystats/minecraft")
        self.assertEqual(response["downloadUrl"], releases.ORIGIN + "/downloads/skystats/12/SkyStats.jar")
        self.assertEqual(response["sha256"], hashlib.sha256(binary).hexdigest())
        self.assertEqual((self.root / "downloads/skystats/12/SkyStats.jar").read_bytes(), binary)
        for file in self.root.rglob("*.json"):
            self.assertNotRegex(file.read_text(), "private.example|PRIVATE|source.tar.gz|zipball|browser_download")

    def test_no_guessing_cpu(self):
        data = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"test"
        entries = [asset(f"TI-ReSpire-1.2.3-windows-{cpu}.msi", data, i)
                   for i, cpu in enumerate(["arm64", "x64"], 1)]
        with patch.object(releases, "github", return_value=release(*entries)):
            source = releases.read_latest("ti-respire")
        with patch.object(releases, "github", lambda _, output: output.write(data)):
            releases.publish(self.root, "ti-respire", source)
        self.assertIsNone(self.json("ti-respire/windows")["downloadUrl"])
        self.assertTrue(self.json("ti-respire/windows-x64")["downloadUrl"].endswith("-x64.msi"))
        self.assertEqual(self.json("ti-respire/linux")["status"], "no-package")
        self.assertIsNone(self.json("ti-respire/linux")["version"])

    def test_broken_and_too_large(self):
        with patch.object(releases, "github", return_value=release(asset("SkyStats.jar", b"12345"))):
            source = releases.read_latest("skystats")
        with patch.object(releases, "github", lambda _, output: output.write(b"54321")):
            with self.assertRaisesRegex(ValueError, "digest"):
                releases.publish(self.root, "skystats", source)
        source["assets"][0]["size"] = releases.MAX_BYTES + 1
        with self.assertRaisesRegex(ValueError, "budget"):
            build.generate(self.root, {"skystats": source}, False)
