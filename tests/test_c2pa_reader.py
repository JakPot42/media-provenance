"""Tests for c2pa_reader.py against the real, checked-in demo assets --
real C2PA manifests, real ES256 signatures, verified with the actual
official c2pa-python SDK (no mocking of the SDK itself)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from c2pa_reader import check_provenance
from config import DEMO_ASSETS_DIR

NO_PROVENANCE = os.path.join(DEMO_ASSETS_DIR, "no_provenance.png")
SIGNED = os.path.join(DEMO_ASSETS_DIR, "signed_demo.png")
TAMPERED = os.path.join(DEMO_ASSETS_DIR, "tampered_demo.png")


class TestNoProvenanceAsset:
    def test_status_not_found(self):
        result = check_provenance(NO_PROVENANCE)
        assert result.status == "not_found"

    def test_no_crash_no_manifest(self):
        result = check_provenance(NO_PROVENANCE)
        assert result.manifest is None
        assert result.certificate_trusted is None
        assert result.cryptographically_consistent is None


class TestSignedAsset:
    def test_status_found(self):
        result = check_provenance(SIGNED)
        assert result.status == "found"

    def test_validation_state_valid(self):
        result = check_provenance(SIGNED)
        assert result.validation_state == "Valid"

    def test_cryptographically_consistent(self):
        result = check_provenance(SIGNED)
        assert result.cryptographically_consistent is True

    def test_certificate_untrusted_by_default(self):
        # The bundled fixture is the official C2PA TEST-ONLY cert chain --
        # it is not, and should not be, chained to a real trust anchor.
        result = check_provenance(SIGNED)
        assert result.certificate_trusted is False

    def test_manifest_has_claim_generator_info(self):
        result = check_provenance(SIGNED)
        assert result.manifest is not None
        assert result.manifest.get("claim_generator_info")

    def test_manifest_has_created_action(self):
        result = check_provenance(SIGNED)
        actions = []
        for assertion in result.manifest.get("assertions", []):
            if assertion.get("label", "").startswith("c2pa.actions"):
                actions.extend(assertion["data"]["actions"])
        assert any(a.get("action") == "c2pa.created" for a in actions)


class TestTamperedAsset:
    def test_status_found_but_invalid(self):
        result = check_provenance(TAMPERED)
        assert result.status == "found"
        assert result.validation_state == "Invalid"

    def test_cryptographically_inconsistent(self):
        result = check_provenance(TAMPERED)
        assert result.cryptographically_consistent is False

    def test_hash_mismatch_failure_present(self):
        result = check_provenance(TAMPERED)
        codes = {f.get("code") for f in result.validation_failures}
        assert "assertion.dataHash.mismatch" in codes


class TestNonexistentFile:
    def test_missing_file_returns_error_status_not_crash(self):
        result = check_provenance(os.path.join(DEMO_ASSETS_DIR, "does_not_exist.png"))
        assert result.status == "error"
        assert result.error_message
