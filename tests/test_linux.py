import hashlib
import json
from pathlib import Path
import struct
import subprocess
import unittest
from unittest.mock import patch

from scripts import sync_casks as sync
from scripts import verify_macos as mac


class LinuxReleaseTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(sync.SOURCES.read_text())["stein"]
        self.pin = self.source["signer_sha256"]

    def test_linux_has_no_unsigned_fallback(self):
        with patch.object(sync.sys, "platform", "linux"), \
                patch.object(mac, "verify_archive", side_effect=ValueError("signature")) as verifier:
            with self.assertRaisesRegex(ValueError, "signature"):
                sync.verify_signatures(None, self.source)
            verifier.assert_called_once_with(None, self.source)

    def test_openssl_rejects_invalid_cms(self):
        with self.assertRaises(subprocess.CalledProcessError):
            mac.verify_cms(b"directory", b"not a CMS signature", self.pin)

    def test_wrong_signer_rejected_after_cms_verification(self):
        def openssl(command, **kwargs):
            work = Path(kwargs["cwd"])
            (work / "verified").write_bytes(b"directory")
            (work / "signer.pem").write_text("-----BEGIN CERTIFICATE-----\nYWJj\n-----END CERTIFICATE-----\n")
            return subprocess.CompletedProcess(command, 0)

        with patch.object(mac.subprocess, "run", side_effect=openssl):
            with self.assertRaisesRegex(ValueError, "signer fingerprint"):
                mac.verify_cms(b"directory", b"cms", self.pin)

    def test_code_directory_seals_pages_and_special_slots(self):
        # Isolate the CodeDirectory checks from the CMS and Mach-O readers.
        data = b"X" * 4200
        name = b"test.app\0"
        special = [b"resources", b"requirements", b"plist"]
        pages = [data[:4096], data[4096:]]
        offset = 88 + len(name) + 32 * len(special)
        header = struct.pack(">7I4B", 0x20400, 0, offset, 88, 3, 2, len(data), 32, 2, 0, 12)
        directory = (bytes(8) + header).ljust(88, b"\0") + name
        directory += b"".join(hashlib.sha256(part).digest() for part in special + pages)
        blobs = {0: directory, 2: b"requirements", 0x10000: bytes(8) + b"cms"}
        with patch.object(mac, "signature_blobs", return_value=(len(data), blobs)), \
                patch.object(mac, "verify_cms") as cms:
            result = mac.verify_code(data, "test.app", self.pin, b"plist", b"resources")
            self.assertEqual(result, hashlib.sha256(directory).digest()[:20])
            cms.assert_called_once_with(directory, b"cms", self.pin)
            for payload, ident, info, resources in [
                (data[:-1] + b"Y", "test.app", b"plist", b"resources"),
                (data, "another.app", b"plist", b"resources"),
                (data, "test.app", b"edited", b"resources"),
                (data, "test.app", b"plist", b"edited"),
            ]:
                with self.assertRaises(ValueError):
                    mac.verify_code(payload, ident, self.pin, info, resources)

    def test_missing_and_invalid_signature_commands(self):
        header = struct.pack("<8I", 0xfeedfacf, 0x0100000c, 0, 2, 1, 16, 0, 0)
        for code in (0, 0x1d):
            with self.assertRaises(ValueError):
                mac.signature_blobs(header + struct.pack("<4I", code, 16, 47, 0))

    def test_workflow_releases_lock_before_pages(self):
        sync_text = (sync.ROOT / ".github/workflows/sync-casks.yml").read_text()
        pages = (sync.ROOT / ".github/workflows/pages.yml").read_text()
        for workflow in (sync_text, pages):
            self.assertNotIn("macos-", workflow)
            self.assertIn("runs-on: ubuntu-24.04", workflow)
        self.assertIn("/home/linuxbrew/.linuxbrew/bin", pages)
        before, publish = sync_text.split("  publish:\n", 1)
        self.assertNotIn("concurrency:", before)
        self.assertIn("queue: max", publish)
        self.assertIn('git merge-base --is-ancestor "$SCANNED_SHA" HEAD', publish)
        self.assertIn('git diff --exit-code "$SCANNED_SHA" HEAD -- scripts .github/workflows "Casks/$CASK.rb"', publish)
        self.assertIn("git rev-parse HEAD", publish)
