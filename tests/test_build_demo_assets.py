"""Tests for build_demo_assets.py — writes to a temp dir, never touches
the checked-in demo_assets/ used by other tests."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from build_demo_assets import build
from c2pa_reader import check_provenance


class TestBuild:
    def test_writes_three_files(self, tmp_path):
        paths = build(out_dir=str(tmp_path))
        assert os.path.exists(paths["no_provenance"])
        assert os.path.exists(paths["signed"])
        assert os.path.exists(paths["tampered"])

    def test_no_provenance_asset_has_no_manifest(self, tmp_path):
        paths = build(out_dir=str(tmp_path))
        result = check_provenance(paths["no_provenance"])
        assert result.status == "not_found"

    def test_signed_asset_verifies_and_is_untrusted(self, tmp_path):
        paths = build(out_dir=str(tmp_path))
        result = check_provenance(paths["signed"])
        assert result.status == "found"
        assert result.cryptographically_consistent is True
        assert result.certificate_trusted is False

    def test_tampered_asset_fails_hash_check(self, tmp_path):
        paths = build(out_dir=str(tmp_path))
        result = check_provenance(paths["tampered"])
        assert result.cryptographically_consistent is False

    def test_tampered_and_signed_differ_by_construction(self, tmp_path):
        paths = build(out_dir=str(tmp_path))
        with open(paths["signed"], "rb") as f:
            signed_bytes = f.read()
        with open(paths["tampered"], "rb") as f:
            tampered_bytes = f.read()
        assert signed_bytes != tampered_bytes
        assert len(signed_bytes) == len(tampered_bytes)
