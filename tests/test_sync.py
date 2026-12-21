import hashlib
import io
import json
import os
from pathlib import Path
import plistlib
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts import sync_casks as sync


class SyncTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "Casks").mkdir()
        self.sources = json.loads(sync.SOURCES.read_text())
        self.sources = {"stein": self.sources["stein"]}
        self.source = self.sources["stein"]
        self.source.pop("companion")
        self.path = self.root / "Casks/stein.rb"
        _, text, current, pinned = sync.read_cask(sync.ROOT, "stein", self.source)
        self.original = text.replace(f'version "{current}"', 'version "0.3.9"').replace(pinned, "0" * 64)
        self.path.write_text(self.original)
        self.project = {"id": self.source["repository_id"], "private": False,
                        "full_name": self.source["repository"]}
        self.package()
        self.original_download = sync.download
        mock = patch.object(sync, "download", side_effect=self.fetch)
        self.download = mock.start()
        self.addCleanup(mock.stop)

    def package(self, version="0.3.10", bundle=None, extra=None, arch="cffaedfe0c000001"):
        info = {"CFBundleIdentifier": self.source["bundle_id"], "CFBundleExecutable": "Stein",
                "CFBundleShortVersionString": version, "LSMinimumSystemVersion": self.source["minimum_macos"]}
        info.update(bundle or {})
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("Stein.app/Contents/Info.plist", plistlib.dumps(info))
            for path in ["Contents/MacOS/Stein", *self.source["required_files"]]:
                entry = zipfile.ZipInfo("Stein.app/" + path)
                entry.external_attr = 0o100755 << 16
                z.writestr(entry, bytes.fromhex(arch))
            if extra:
                z.writestr(extra, b"unexpected")
        self.data = stream.getvalue()
        self.sha = hashlib.sha256(self.data).hexdigest()
        filename = f"Stein-{version}.zip"
        url = f'https://github.com/{self.source["repository"]}/releases/download/v{version}/{filename}'
        self.asset = {"name": filename, "state": "uploaded", "size": len(self.data),
                      "browser_download_url": url, "digest": "sha256:" + self.sha}
        self.release = {"tag_name": "v" + version, "draft": False, "prerelease": False,
                        "assets": [self.asset]}

    def fetch(self, url, output, limit):
        repo = "https://api.github.com/repos/" + self.source["repository"]
        if url == repo:
            output.write_text(json.dumps(self.project))
        elif url == repo + "/releases/latest":
            output.write_text(json.dumps(self.release))
        else:
            self.assertEqual(url, self.asset["browser_download_url"])
            output.write_bytes(self.data)

    def scan(self, verify_current=False):
        return sync.scan(self.root, self.sources, verify_current)

    def rejected(self):
        with self.assertRaises(RuntimeError):
            self.scan()
        self.assertEqual(self.path.read_text(), self.original)

    def test_numeric_upgrade_only_touches_two_lines_then_becomes_idempotent(self):
        changes = self.scan()
        self.assertEqual(changes, {"stein": {"version": "0.3.10", "sha256": self.sha}})
        sync.apply(self.root, self.sources, changes)
        expected = self.original.replace('version "0.3.9"', 'version "0.3.10"').replace("0" * 64, self.sha)
        self.assertEqual(self.path.read_text(), expected)
        self.download.reset_mock()
        self.assertEqual(self.scan(), {})
        self.assertEqual(self.download.call_count, 2)
        self.assertEqual(self.scan(verify_current=True), {})
        self.assertEqual(self.download.call_count, 5)

    def test_tags_downgrades_and_replaced_files(self):
        for tag in ("v0.3.8", "v0.3.10-rc1", "v1.0.0\nx=1", "latest", "v00.3.10"):
            with self.subTest(tag=tag):
                self.release["tag_name"] = tag
                self.rejected()
        self.package("0.3.9")
        self.rejected()

    def test_draft_prerelease_and_ambiguous_assets(self):
        for change in ({"draft": True}, {"prerelease": True}, {"assets": []},
                       {"assets": [self.asset, self.asset]}):
            with self.subTest(change=change), patch.dict(self.release, change):
                self.rejected()

    def test_repository_and_asset_identity(self):
        for change in ({"private": True}, {"id": 12345}, {"full_name": "someone/Stein"}):
            with patch.dict(self.project, change):
                self.rejected()
        for change in ({"digest": None}, {"digest": "sha256:" + "c" * 64},
                       {"browser_download_url": "https://example.com/other.zip"},
                       {"state": "new"}, {"size": 0}, {"size": sync.MAX_ZIP + 1}):
            with patch.dict(self.asset, change):
                self.rejected()

    def test_invalid_archives(self):
        self.data = self.data[:-1]
        self.rejected()
        self.asset.update(size=len(self.data), digest="sha256:" + hashlib.sha256(self.data).hexdigest())
        self.rejected()
        self.package(extra="Stein.app/../other")
        self.rejected()
        self.package(arch="cffaedfe07000001")
        self.rejected()
        self.package()
        self.source["required_files"].append("Contents/missing")
        self.rejected()

    def test_wrong_bundle(self):
        for change in ({"CFBundleIdentifier": "other.app"}, {"CFBundleShortVersionString": "0.3.9"},
                       {"LSMinimumSystemVersion": "99.0"}, {"CFBundleExecutable": "other"}):
            with self.subTest(change=change):
                self.package(bundle=change)
                self.rejected()

    def test_apply_revalidates_the_plan(self):
        row = {"version": "0.3.10", "sha256": self.sha}
        for plan in ({"../stein": row}, {"stein": {**row, "url": "bad"}},
                     {"stein": {**row, "version": "0.3.8"}}, {"stein": {**row, "sha256": "a\nx=1"}},
                     {"stein": {**row, "version": "0.3.10\nother"}}):
            with self.assertRaises(ValueError):
                sync.apply(self.root, self.sources, plan)
        self.assertEqual(self.path.read_text(), self.original)

    def test_edited_recipe_is_not_overwritten(self):
        self.path.write_text(self.original.replace("github.com/", "example.com/"))
        with self.assertRaises(RuntimeError):
            self.scan()
        self.download.assert_not_called()

    def test_read_token_only_goes_to_the_api_without_following_redirects(self):
        target = self.root / "download"
        target.write_bytes(b"ok")
        with patch.dict(os.environ, TAP_READ_TOKEN="test-value"), patch.object(sync.subprocess, "run") as call:
            call.return_value.returncode = 0
            call.return_value.stdout = b"HTTP 200"
            self.original_download("https://api.github.com/repos/hawkiyc-research/Stein", target, 100)
            self.assertNotIn("--location", call.call_args.args[0])
            self.assertNotIn("test-value", str(call.call_args.args))
            self.assertNotIn("TAP_READ_TOKEN", call.call_args.kwargs["env"])
            self.assertEqual(call.call_args.kwargs["input"], b"Authorization: Bearer test-value\n")
            self.original_download(self.asset["browser_download_url"], target, 100)
            self.assertIn("--location", call.call_args.args[0])
            self.assertNotIn("TAP_READ_TOKEN", call.call_args.kwargs["env"])
            self.assertIsNone(call.call_args.kwargs["input"])
            call.return_value.stdout = b"HTTP 403 remaining=0"
            with self.assertRaisesRegex(ValueError, "HTTP 403 remaining=0"):
                self.original_download("https://api.github.com/repos/x/y", target, 100)

    def test_bounded_multi_project_scan(self):
        rows = {"b": {"version": "1.2.3", "sha256": "b" * 64}, "a": None}
        with patch.dict(os.environ, TAP_SYNC_JOBS="2"):
            self.assertLessEqual(sync.worker_count(10), 2)
            with patch.object(sync, "scan_one", side_effect=lambda root, name, src, verify: rows[name]):
                self.assertEqual(sync.scan(self.root, {name: {} for name in rows}, False), {"b": rows["b"]})



class PairedReleaseTests(unittest.TestCase):
    def setUp(self):
        self.all = json.loads(sync.SOURCES.read_text())
        self.pair = sync.select_sources(self.all, "stein")

    def test_selection_from_either_cask(self):
        self.assertEqual(set(self.pair), {"stein", "stein-updater"})
        self.assertEqual(sync.select_sources(self.all, "stein-updater"), self.pair)
        self.assertEqual(list(sync.select_sources(self.all, "session-history-exporter")), ["session-history-exporter"])

    def test_both_archives_required_before_any_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Casks").mkdir()
            originals = {}
            for name, source in self.pair.items():
                path, original, _, _ = sync.read_cask(sync.ROOT, name, source)
                target = root / "Casks" / path.name
                originals[target] = original
                target.write_text(original)
            main = {"version": "90.0.1", "sha256": "a" * 64}
            helper = {**main, "sha256": "b" * 64}
            for invalid in ({"stein": main}, {"stein-updater": helper},
                            {"stein": main, "stein-updater": main},
                            {"stein": main, "stein-updater": {**helper, "version": "90.0.2"}}):
                with self.assertRaises(ValueError):
                    sync.apply(root, self.all, invalid)
                self.assertTrue(all(path.read_text() == text for path, text in originals.items()))
            sync.apply(root, self.all, {"stein": main, "stein-updater": helper})
            for name, source in self.pair.items():
                self.assertEqual(sync.read_cask(root, name, source)[2], "90.0.1")

    def test_missing_asset_or_changed_companion_path_stops_sync(self):
        with patch.object(sync, "scan_one", side_effect=lambda root, name, *_:
                          {"version": "90.0.1", "sha256": "a" * 64} if name == "stein" else None):
            with self.assertRaises(ValueError):
                sync.scan(sync.ROOT, self.pair, True)
        with self.assertRaises(ValueError):
            sync.read_cask(sync.ROOT, "stein-updater", {**self.pair["stein-updater"], "target": "/other"})


if __name__ == "__main__":
    unittest.main()
