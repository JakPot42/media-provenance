"""End-to-end CLI tests against the real checked-in demo assets. No
network calls (DEMO_MODE=True is the default)."""
from __future__ import annotations

import json
import os
import sys

from click.testing import CliRunner

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import DEMO_ASSETS_DIR
from main import cli

NO_PROVENANCE = os.path.join(DEMO_ASSETS_DIR, "no_provenance.png")
SIGNED = os.path.join(DEMO_ASSETS_DIR, "signed_demo.png")
TAMPERED = os.path.join(DEMO_ASSETS_DIR, "tampered_demo.png")


def _run(*args):
    runner = CliRunner()
    return runner.invoke(cli, args)


def _flat(text: str) -> str:
    """Collapses whitespace/newlines and strips ASCII2 box-border
    characters -- Rich word-wraps panel text across lines at the terminal
    width and pads each line with `| ... |`, so a multi-word phrase can be
    split across lines (and separated by border pipes) in raw output even
    though it reads as one continuous phrase on screen. Normalizing this
    before a substring check reflects what a user actually reads, not
    this Panel's line-wrap/border layout."""
    stripped = text.replace("|", " ").replace("+", " ").replace("-", " ")
    return " ".join(stripped.split())


class TestScopeDisclaimerAlwaysPresent:
    def test_on_check_table(self):
        result = _run("check", SIGNED)
        assert result.exit_code == 0
        assert "NOT a deepfake detector" in _flat(result.output)

    def test_on_demo(self):
        result = _run("demo")
        assert result.exit_code == 0
        assert "NOT a deepfake detector" in _flat(result.output)

    def test_group_help_mentions_scope(self):
        result = _run("--help")
        assert "NOT a deepfake detector" in result.output


class TestAbsenceDisclaimerAlwaysPresent:
    def test_table_mode(self):
        result = _run("check", NO_PROVENANCE)
        assert "NOT evidence that content is fake" in _flat(result.output)

    def test_json_mode(self):
        result = _run("check", NO_PROVENANCE, "--format", "json")
        data = json.loads(result.output)
        assert "NOT evidence" in data["absence_disclaimer"]

    def test_absent_when_provenance_found(self):
        result = _run("check", SIGNED, "--format", "json")
        data = json.loads(result.output)
        assert data["absence_disclaimer"] is None


class TestCheckCommand:
    def test_signed_asset_table(self):
        result = _run("check", SIGNED)
        assert result.exit_code == 0
        assert "CONSISTENT" in result.output
        assert "UNTRUSTED" in result.output

    def test_tampered_asset_table(self):
        result = _run("check", TAMPERED)
        assert result.exit_code == 0
        assert "FAILED" in result.output

    def test_json_output_is_valid_json(self):
        result = _run("check", SIGNED, "--format", "json")
        data = json.loads(result.output)
        assert data["status"] == "found"
        assert data["cryptographically_consistent"] is True
        assert data["certificate_trusted"] is False

    def test_multiple_files_in_one_invocation(self):
        result = _run("check", NO_PROVENANCE, SIGNED, TAMPERED)
        assert result.exit_code == 0
        assert _flat(result.output).count("NOT a deepfake detector") == 1  # banner printed once

    def test_nonexistent_file_fails_cleanly(self):
        result = _run("check", "no_such_file.png")
        assert result.exit_code != 0


class TestDemoCommand:
    def test_runs_all_three_cases(self):
        result = _run("demo")
        assert result.exit_code == 0
        assert "Demo 1" in result.output
        assert "Demo 2" in result.output
        assert "Demo 3" in result.output

    def test_shows_both_crypto_and_trust_distinctly(self):
        result = _run("demo")
        assert "Cryptographic signature/hash" in result.output
        assert "Signing certificate trust" in result.output


class TestBuildAssetsCommand:
    def test_regenerates_checked_in_assets(self):
        result = _run("build-assets")
        assert result.exit_code == 0
        assert os.path.exists(SIGNED)
