"""Tests for explain.py — DEMO_MODE deterministic path only (no network
calls, consistent with every other Claude-calling project in this
portfolio). Also verifies Claude's role stays narrow: it is fed
already-computed facts, never asked to judge them."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from c2pa_reader import check_provenance
from config import DEMO_ASSETS_DIR
from explain import explain_provenance

SIGNED = os.path.join(DEMO_ASSETS_DIR, "signed_demo.png")
TAMPERED = os.path.join(DEMO_ASSETS_DIR, "tampered_demo.png")
NO_PROVENANCE = os.path.join(DEMO_ASSETS_DIR, "no_provenance.png")


class TestExplainProvenance:
    def test_empty_string_when_not_found(self):
        result = check_provenance(NO_PROVENANCE)
        assert explain_provenance(result) == ""

    def test_mentions_claim_generator(self):
        result = check_provenance(SIGNED)
        text = explain_provenance(result)
        assert "Media Provenance Verification Tool" in text

    def test_mentions_passed_when_consistent(self):
        result = check_provenance(SIGNED)
        text = explain_provenance(result)
        assert "PASSED" in text

    def test_mentions_failed_when_tampered(self):
        result = check_provenance(TAMPERED)
        text = explain_provenance(result)
        assert "FAILED" in text

    def test_mentions_untrusted_when_cert_untrusted(self):
        result = check_provenance(SIGNED)
        text = explain_provenance(result)
        assert "NOT independently trusted" in text

    def test_never_claims_content_is_fake_or_real(self):
        # The explainer must describe metadata, not make an authenticity
        # claim about the underlying pixels -- check the forbidden words
        # don't appear in the deterministic template's output.
        for path in (SIGNED, TAMPERED):
            result = check_provenance(path)
            text = explain_provenance(result).lower()
            for forbidden in ("this image is real", "this image is fake", "deepfake", "authentic image"):
                assert forbidden not in text
