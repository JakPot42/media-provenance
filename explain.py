"""explain.py — plain-language explanation of what a provenance result
shows. Claude's job is narrow: turn structured manifest fields into a
readable paragraph. It never decides validity or trust -- those are
already-computed booleans from c2pa_reader.py (the real SDK's output),
and Claude is told what they are rather than asked to judge them.

The scope/absence disclaimers are NEVER produced by Claude and NEVER
skipped -- they are fixed strings from config.py, always prepended by
dashboard.py regardless of DEMO_MODE, live mode, or any Claude error.
That is a deliberate, non-negotiable design choice: the most important
compliance statement in this project must not depend on an LLM call
succeeding.
"""
from __future__ import annotations

from config import ACTION_LABELS, CLAUDE_MODEL, DEMO_MODE, DIGITAL_SOURCE_TYPE_LABELS
from models import ProvenanceResult


def _extract_actions(manifest: dict) -> list[dict]:
    actions = []
    for assertion in manifest.get("assertions", []):
        if assertion.get("label", "").startswith("c2pa.actions"):
            actions.extend(assertion.get("data", {}).get("actions", []))
    return actions


def _demo_explain(result: ProvenanceResult) -> str:
    manifest = result.manifest or {}
    generator = "an unspecified tool"
    if manifest.get("claim_generator_info"):
        info = manifest["claim_generator_info"][0]
        generator = f"{info.get('name', 'an unspecified tool')} {info.get('version', '')}".strip()

    actions = _extract_actions(manifest)
    action_phrases = []
    for a in actions:
        code = a.get("action", "")
        label = ACTION_LABELS.get(code, code)
        source = a.get("digitalSourceType")
        source_label = DIGITAL_SOURCE_TYPE_LABELS.get(source) if source else None
        phrase = label if not source_label else f"{label} ({source_label})"
        action_phrases.append(phrase)

    sig = manifest.get("signature_info", {})
    signer = sig.get("common_name") or sig.get("issuer") or "an unidentified signer"

    lines = [
        f"This file's C2PA manifest claims it was processed by: {generator}.",
        f"Recorded action(s): {', '.join(action_phrases) if action_phrases else 'none recorded'}.",
        f"Manifest signed by: {signer}.",
        (
            "Signature/content hash check: PASSED (internally consistent)."
            if result.cryptographically_consistent
            else "Signature/content hash check: FAILED (content does not match what was signed)."
        ),
        (
            "Signer identity: NOT independently trusted by this installation "
            "(no matching trust anchor) -- this does not mean the manifest "
            "was tampered with, only that we cannot vouch for who the signer "
            "claims to be."
            if not result.certificate_trusted
            else "Signer identity: chains to a recognized trust anchor."
        ),
    ]
    return "\n".join(lines)


_SYSTEM_PROMPT = """\
You explain C2PA (content provenance) manifest data in plain language for \
a non-technical reader. You are given already-computed facts: whether the \
cryptographic signature/hash check passed, and whether the signing \
certificate is trusted. Do NOT re-judge or contradict those facts, and do \
NOT make any claim about whether the underlying image or video content is \
authentic, real, AI-generated, or manipulated -- you are describing \
metadata about who claims to have created/edited the file and when, \
nothing about the pixels themselves. Write 3-5 sentences, no headers, no \
markdown.
"""


def _claude_explain(result: ProvenanceResult) -> str:
    try:
        import anthropic
        client = anthropic.Anthropic()
        manifest = result.manifest or {}
        actions = _extract_actions(manifest)
        prompt = (
            f"Claim generator info: {manifest.get('claim_generator_info')}\n"
            f"Title: {manifest.get('title')}\n"
            f"Actions: {actions}\n"
            f"Signature info: {manifest.get('signature_info')}\n"
            f"Cryptographic signature/hash check passed: {result.cryptographically_consistent}\n"
            f"Signing certificate trusted: {result.certificate_trusted}\n"
        )
        msg = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=400,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()
    except Exception:
        # Same doctrine as every Claude call site in this portfolio: catch
        # Exception (SDK raises TypeError on a missing key, not
        # anthropic.APIError), fall back rather than crash.
        return _demo_explain(result)


def explain_provenance(result: ProvenanceResult) -> str:
    if result.status != "found":
        return ""
    return _demo_explain(result) if DEMO_MODE else _claude_explain(result)
