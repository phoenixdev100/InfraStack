"""Unit tests for the pinned tool installer (scripts/setup/toolchain.py)."""

from __future__ import annotations

import bz2
import io
import json
import tarfile
import zipfile

import pytest
import toolchain


def test_parse_checksum_file_handles_gnu_and_binary_markers():
    text = "abc123  tool_linux_amd64.tar.gz\nDEF456 *tool_windows_amd64.zip\n\n"
    assert toolchain.parse_checksum_file(text) == {
        "tool_linux_amd64.tar.gz": "abc123",
        "tool_windows_amd64.zip": "def456",
    }


def test_extract_zip_targz_bz2_and_raw():
    payload = b"#!binary"
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w") as zf:
        zf.writestr("dir/tool.exe", payload)
    tbuf = io.BytesIO()
    with tarfile.open(fileobj=tbuf, mode="w:gz") as tf:
        info = tarfile.TarInfo("dir/tool")
        info.size = len(payload)
        tf.addfile(info, io.BytesIO(payload))
    assert toolchain.extract(zbuf.getvalue(), "https://x/t.zip", "dir/tool.exe") == payload
    assert toolchain.extract(tbuf.getvalue(), "https://x/t.tar.gz", "dir/tool") == payload
    assert toolchain.extract(bz2.compress(payload), "https://x/t.bz2", None) == payload
    assert toolchain.extract(payload, "https://x/tool", None) == payload


def test_install_rejects_checksum_mismatch(monkeypatch, tmp_path):
    monkeypatch.setattr(toolchain, "fetch", lambda url, timeout=120: b"tampered")
    monkeypatch.setattr(toolchain, "TOOLS_BIN", tmp_path)
    entry = {"url": "https://x/tool", "algo": "sha256", "digest": "0" * 64, "version": "1.0.0"}
    with pytest.raises(RuntimeError, match="checksum mismatch"):
        toolchain.install("tool", entry, "linux-amd64")
    assert not list(tmp_path.iterdir()), "nothing may be written when verification fails"


def test_lockfile_covers_every_manifest_tool_and_platform():
    manifest = toolchain.load_manifest()
    lock = json.loads(toolchain.LOCKFILE.read_text(encoding="utf-8"))
    for name, spec in manifest["tools"].items():
        assert name in lock["tools"], f"{name} missing from lock - run update_tool_checksums.py"
        assert lock["tools"][name]["version"] == spec["version"], f"{name}: lock is stale"
        for plat in spec["artifacts"]:
            art = lock["tools"][name]["artifacts"][plat]
            assert len(art["digest"]) in (64, 128)
            assert art["url"].startswith("https://")
