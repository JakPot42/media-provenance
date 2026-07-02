"""c2pa_reader.py — wraps the real, official c2pa-python library
(contentauth/c2pa-python, the Content Authenticity Initiative's Python
binding for c2pa-rs). No custom parsing of manifest bytes happens here --
every structural and cryptographic check is delegated to the actual C2PA
reference SDK.

Two questions this module keeps deliberately separate, because the C2PA
SDK itself keeps them separate:

  1. Is the manifest CRYPTOGRAPHICALLY CONSISTENT? (the claim signature
     validates, and the content hash matches what was signed -- i.e. has
     it been tampered with since signing)
  2. Is the signing CERTIFICATE TRUSTED? (is its issuer chained to a
     trust anchor this installation recognizes)

A manifest can be cryptographically consistent (nothing was tampered
with) while its certificate is untrusted (we don't have a reason to
believe the claimed signer's identity) -- these are different questions
with different answers, and collapsing them into one "verified" badge
would misrepresent what C2PA actually checked.
"""
from __future__ import annotations

import json

import c2pa

from config import UNTRUSTED_CERT_CODES
from models import ProvenanceResult


def check_provenance(file_path: str) -> ProvenanceResult:
    try:
        with c2pa.Reader(file_path) as reader:
            data = json.loads(reader.json())
    except c2pa.C2paError.ManifestNotFound:
        return ProvenanceResult(file_path=file_path, status="not_found")
    except c2pa.C2paError as exc:
        return ProvenanceResult(file_path=file_path, status="error", error_message=str(exc))
    except Exception as exc:  # noqa: BLE001 -- surface any SDK/file error, don't crash the CLI
        return ProvenanceResult(file_path=file_path, status="error", error_message=str(exc))

    active_id = data.get("active_manifest")
    manifests = data.get("manifests") or {}
    manifest = manifests.get(active_id) if active_id else None

    results = (data.get("validation_results") or {}).get("activeManifest") or {}
    successes = results.get("success") or []
    failures = results.get("failure") or []

    validation_state = data.get("validation_state")

    trust_failures = [f for f in failures if f.get("code") in UNTRUSTED_CERT_CODES]
    certificate_trusted = len(trust_failures) == 0

    return ProvenanceResult(
        file_path=file_path,
        status="found",
        manifest=manifest,
        validation_state=validation_state,
        validation_successes=successes,
        validation_failures=failures,
        certificate_trusted=certificate_trusted,
    )
