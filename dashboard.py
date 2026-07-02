"""Rich terminal dashboard — ASCII-safe for Windows cp1252 console."""
from __future__ import annotations

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from config import ABSENCE_DISCLAIMER, ADOPTION_CONTEXT, SCOPE_DISCLAIMER
from models import ProvenanceResult

console = Console(width=110)

_BANNER = "[bold cyan]Media Provenance Verification Tool[/bold cyan]  [dim]v1.0[/dim]"


def print_banner() -> None:
    console.print()
    console.print(_BANNER)
    console.print(Panel(SCOPE_DISCLAIMER, box=box.ASCII2, border_style="yellow", title="[bold yellow]Scope[/bold yellow]"))


def _print_absence_notice() -> None:
    console.print(Panel(
        ABSENCE_DISCLAIMER,
        box=box.ASCII2,
        border_style="yellow",
        title="[bold yellow]No provenance metadata found[/bold yellow]",
    ))
    console.print("[dim]Adoption context:[/dim]")
    for line in ADOPTION_CONTEXT:
        console.print(f"  [dim]- {line}[/dim]")
    console.print()


def print_result(result: ProvenanceResult, explanation: str) -> None:
    console.rule(f"[bold]{result.file_path}[/bold]")

    if result.status == "not_found":
        _print_absence_notice()
        return

    if result.status == "error":
        console.print(f"[red]Could not read this file: {result.error_message}[/red]")
        console.print("[dim]This is a file-format/read error, not a provenance finding -- it is not evidence of anything about the content.[/dim]")
        return

    crypto_ok = result.cryptographically_consistent
    crypto_color = "green" if crypto_ok else "bold red"
    crypto_label = "CONSISTENT (not tampered since signing)" if crypto_ok else "FAILED (content changed since signing)"

    trust_color = "green" if result.certificate_trusted else "yellow"
    trust_label = "TRUSTED" if result.certificate_trusted else "UNTRUSTED (no recognized trust anchor)"

    t = Table(box=box.ASCII2, show_header=False)
    t.add_row("Cryptographic signature/hash", f"[{crypto_color}]{crypto_label}[/{crypto_color}]")
    t.add_row("Signing certificate trust", f"[{trust_color}]{trust_label}[/{trust_color}]")
    console.print(t)
    console.print(
        "[dim]These are two different questions: whether the manifest was "
        "tampered with after signing (crypto check) vs. whether we recognize "
        "the signer's identity (trust check). A valid signature from an "
        "untrusted certificate means the content matches what was signed, "
        "but we can't vouch for who signed it.[/dim]\n"
    )

    if result.validation_failures:
        console.print("[bold]Validation findings:[/bold]")
        for f in result.validation_failures:
            console.print(f"  [red]FAIL[/red] {f.get('code')}: {f.get('explanation')}")
        console.print()

    console.print("[bold]Plain-language summary:[/bold]")
    console.print(explanation)
    console.print()


def print_json(data) -> None:
    import json
    console.print_json(json.dumps(data))
