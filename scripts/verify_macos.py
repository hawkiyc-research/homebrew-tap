"""Verify the fixed, thin arm64 format used by the signed Stein releases on Linux.

OpenSSL handles CMS verification. Only the certificate pinned by the tap is
trusted. This is a release-format check, not a general macOS policy evaluator.
"""

import hashlib
import os
from pathlib import Path
import plistlib
import ssl
import struct
import subprocess
import tempfile

MIB = 1024 * 1024


def check(condition, label):
    if not condition:
        raise ValueError(f"Invalid signed release: {label}")


def digest(data):
    return hashlib.sha256(data).digest()


def verify_cms(directory, cms, pin):
    # A self-signed leaf is trusted by its exact DER digest, not the system's
    # S/MIME root list. -signer returns the certificate that verified the CMS.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "directory").write_bytes(directory)
        result = subprocess.run(
            ["openssl", "cms", "-verify", "-binary", "-inform", "DER", "-noverify",
             "-content", "directory", "-signer", "signer.pem", "-out", "verified"],
            cwd=path, input=cms, timeout=30, check=True,
            env={"PATH": os.environ.get("PATH", os.defpath)}, stderr=subprocess.PIPE)
        check(result.returncode == 0 and (path / "verified").read_bytes() == directory, "CMS content")
        pem = (path / "signer.pem").read_text(encoding="ascii")
        check(pem.count("-----BEGIN CERTIFICATE-----") == 1, "expected a single signer")
        check(digest(ssl.PEM_cert_to_DER_cert(pem)).hex() == pin, "signer fingerprint")


def signature_blobs(binary):
    # LC_CODE_SIGNATURE points to the embedded signature at the end of the file.
    magic, cpu, _, kind, count, size = struct.unpack_from("<6I", binary)
    check((magic, cpu, kind) == (0xfeedfacf, 0x0100000c, 2), "arm64 executable")
    offset, signature = 32, None
    check(count <= size // 8 and 32 + size <= len(binary), "load commands")
    for _ in range(count):
        command, length = struct.unpack_from("<II", binary, offset)
        check(length >= 8 and offset + length <= 32 + size, "command length")
        if command == 0x1d:
            check(signature is None and length == 16, "signature command")
            signature, span = struct.unpack_from("<II", binary, offset + 8)
            check(signature >= 32 + size and signature + span == len(binary), "signature bounds")
        offset += length
    check(offset == 32 + size and signature is not None, "missing signature")
    data = memoryview(binary)[signature:]
    magic, length, count = struct.unpack_from(">III", data)
    kinds = {0: 0xfade0c02, 2: 0xfade0c01, 0x10000: 0xfade0b01}
    check(magic == 0xfade0cc0 and count == len(kinds) and length <= len(data), "signature format")
    parts = {}
    end = 12 + count * 8
    for i in range(count):
        slot, start = struct.unpack_from(">II", data, 12 + i * 8)
        check(start >= end and slot in kinds and slot not in parts, "signature index")
        magic, size = struct.unpack_from(">II", data, start)
        end = start + size
        check(magic == kinds[slot] and size >= 8 and end <= length, "signature component")
        parts[slot] = bytes(data[start:end])
    check(end == length, "signature length")
    return signature, parts


def verify_code(binary, identifier, pin, info=None, resources=None):
    limit, parts = signature_blobs(binary)
    directory = parts[0]
    verify_cms(directory, parts[0x10000][8:], pin)
    version, flags, offset, name, special, pages, signed, width, algorithm, _, power = \
        struct.unpack_from(">7I4B", directory, 8)
    check(version == 0x20400 and flags == 0 and (width, algorithm) == (32, 2), "CodeDirectory format")
    check(signed == limit and power in (12, 14), "code limit or page size")
    page = 1 << power
    check(pages == (limit + page - 1) // page and offset + pages * width == len(directory), "page count")
    check(88 <= name < offset - special * width, "identifier offset")
    check(directory[name:offset - special * width].split(b"\0", 1)[0] == identifier.encode(), "identifier")
    slots = [info, parts[2]] if resources is None else [info, parts[2], resources]
    check(special == len(slots), "special slots")
    for number, value in enumerate(slots, 1):
        start = offset - number * width
        expected = digest(value) if value is not None else bytes(width)
        check(directory[start:start + width] == expected, f"special slot {number}")
    view = memoryview(binary)
    for start in range(0, limit, page):
        check(digest(view[start:min(start + page, limit)]) == directory[offset:offset + width], "code page")
        offset += width
    return digest(directory)[:20]


def verify_archive(archive, source):
    """Check every bundle member against the authenticated resource envelopes."""
    root = source["app"] + "/"
    pin = source["signer_sha256"]
    remaining = {n for n in archive.namelist() if n.startswith(root) and not n.endswith("/")}

    def read(name, limit=64 * MIB):
        check(name in remaining and archive.getinfo(name).file_size <= limit, "missing or oversized " + name)
        remaining.remove(name)
        return archive.read(name)

    def bundle(prefix, identifier, executable, children):
        info = read(prefix + "Info.plist", MIB)
        plist = plistlib.loads(info)
        check(plist["CFBundleIdentifier"] == identifier and plist["CFBundleExecutable"] == executable,
              "bundle identity")
        resources = read(prefix + "_CodeSignature/CodeResources", 2 * MIB)
        cdhash = verify_code(read(prefix + "MacOS/" + executable), identifier, pin, info, resources)
        entries = plistlib.loads(resources)["files2"]
        for name, child in children.items():
            check(entries[name]["cdhash"] == child, "nested signature " + name)
        for name, record in entries.items():
            if name not in children:
                check(digest(read(prefix + name)) == record["hash2"], "resource " + name)
        return cdhash

    prefix = root + "Contents/"
    identifier = source["bundle_id"]
    children = {}
    if "Contents/MacOS/SteinLogin" in source["required_files"]:
        children["MacOS/SteinLogin"] = verify_code(read(prefix + "MacOS/SteinLogin"), identifier + ".login", pin)
        helper = "Helpers/SteinAskPass.app"
        children[helper] = bundle(prefix + helper + "/Contents/", identifier + ".askpass", "SteinAskPass", {})
    bundle(prefix, identifier, source["app"].removesuffix(".app"), children)
    check(not remaining, "unsealed bundle files")
