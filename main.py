"""Media Provenance Verification Tool CLI.

Checks image/video files for C2PA (Coalition for Content Provenance and
Authenticity) metadata using the real, official c2pa-python SDK. This is
a PROVENANCE checker, not a deepfake detector -- see config.SCOPE_DISCLAIMER,
printed on every command.
"""
from __future__ import annotations

import os
import sys

import click

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from c2pa_reader import check_provenance
from config import ABSENCE_DISCLAIMER, DEMO_ASSETS_DIR, DEMO_MODE, SCOPE_DISCLAIMER
from dashboard import console, print_banner, print_json, print_result
from explain import explain_provenance


@click.group()
def cli() -> None:
    """
    Media Provenance Verification Tool: checks image/video files for C2PA
    provenance metadata and validates any cryptographic signature present.

    \b
    This is NOT a deepfake detector. It implements no detection model and
    makes no claim about whether content is authentic or manipulated.
    Absence of C2PA metadata is the normal state of most real-world media
    today -- it is never treated as evidence of anything.
    """


@cli.command()
@click.argument("files", nargs=-1, required=True, type=click.Path(exists=True))
@click.option("--format", "fmt", type=click.Choice(["table", "json"]), default="table")
def check(files: tuple[str, ...], fmt: str) -> None:
    """Check one or more media files for C2PA provenance metadata."""
    if fmt == "table":
        print_banner()

    for file_path in files:
        result = check_provenance(file_path)
        explanation = explain_provenance(result)
        if fmt == "json":
            print_json({
                "scope_disclaimer": SCOPE_DISCLAIMER,
                "file": result.file_path,
                "status": result.status,
                "validation_state": result.validation_state,
                "cryptographically_consistent": result.cryptographically_consistent,
                "certificate_trusted": result.certificate_trusted,
                "absence_disclaimer": ABSENCE_DISCLAIMER if result.status == "not_found" else None,
                "explanation": explanation,
            })
        else:
            print_result(result, explanation)

    if fmt == "table" and DEMO_MODE:
        console.print("[dim]DEMO_MODE=True -- plain-language explanation uses a deterministic template, not a live Claude call.[/dim]")


@cli.command()
def demo() -> None:
    """Run the checker against three bundled demo assets: no provenance,
    validly signed (with an untrusted test certificate), and tampered
    after signing."""
    print_banner()
    assets = [
        os.path.join(DEMO_ASSETS_DIR, "no_provenance.png"),
        os.path.join(DEMO_ASSETS_DIR, "signed_demo.png"),
        os.path.join(DEMO_ASSETS_DIR, "tampered_demo.png"),
    ]
    missing = [a for a in assets if not os.path.exists(a)]
    if missing:
        console.print(f"[red]Missing demo assets: {missing}. Run `python build_demo_assets.py` first.[/red]")
        raise SystemExit(1)

    console.rule("[bold]Demo 1: No Provenance Metadata (the common case)[/bold]")
    result = check_provenance(assets[0])
    print_result(result, explain_provenance(result))

    console.rule("[bold]Demo 2: Valid Signature, Untrusted (Test) Certificate[/bold]")
    result = check_provenance(assets[1])
    print_result(result, explain_provenance(result))

    console.rule("[bold]Demo 3: Tampered After Signing[/bold]")
    result = check_provenance(assets[2])
    print_result(result, explain_provenance(result))

    console.print("[dim]DEMO_MODE=True -- plain-language explanations use a deterministic template, not a live Claude call.[/dim]")


@cli.command(name="build-assets")
def build_assets_cmd() -> None:
    """Regenerate the bundled demo assets (real C2PA signing via the
    official test fixtures in fixtures/)."""
    from build_demo_assets import build
    build()


if __name__ == "__main__":
    cli()
