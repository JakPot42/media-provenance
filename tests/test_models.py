"""Tests for models.py — the cryptographically_consistent property logic."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models import ProvenanceResult


class TestCryptographicallyConsistent:
    def test_none_when_not_found(self):
        r = ProvenanceResult(file_path="x", status="not_found")
        assert r.cryptographically_consistent is None

    def test_none_when_error(self):
        r = ProvenanceResult(file_path="x", status="error", error_message="bad file")
        assert r.cryptographically_consistent is None

    def test_true_when_validation_state_valid(self):
        r = ProvenanceResult(file_path="x", status="found", validation_state="Valid")
        assert r.cryptographically_consistent is True

    def test_true_when_only_trust_failures_present(self):
        r = ProvenanceResult(
            file_path="x", status="found", validation_state="Invalid",
            validation_failures=[{"code": "signingCredential.untrusted", "explanation": "untrusted"}],
        )
        assert r.cryptographically_consistent is True

    def test_false_when_hash_mismatch_present(self):
        r = ProvenanceResult(
            file_path="x", status="found", validation_state="Invalid",
            validation_failures=[
                {"code": "signingCredential.untrusted", "explanation": "untrusted"},
                {"code": "assertion.dataHash.mismatch", "explanation": "hash mismatch"},
            ],
        )
        assert r.cryptographically_consistent is False

    def test_false_when_invalid_and_no_failures_listed(self):
        r = ProvenanceResult(file_path="x", status="found", validation_state="Invalid", validation_failures=[])
        assert r.cryptographically_consistent is False
