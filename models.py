"""models.py — shared dataclasses. No logic."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ProvenanceResult:
    file_path: str
    status: str  # "not_found" | "found" | "error"
    manifest: dict | None = None
    validation_state: str | None = None            # "Valid" | "Invalid" | None
    validation_successes: list[dict] = field(default_factory=list)
    validation_failures: list[dict] = field(default_factory=list)
    certificate_trusted: bool | None = None          # None if no manifest at all
    error_message: str | None = None

    @property
    def cryptographically_consistent(self) -> bool | None:
        """Whether the claim signature and content hashes check out --
        NOT the same question as whether the signer's identity is trusted.
        See config.UNTRUSTED_CERT_CODES."""
        if self.status != "found":
            return None
        return self.validation_state == "Valid" or (
            self.validation_state == "Invalid"
            and all(
                f.get("code") in _TRUST_ONLY_FAILURE_CODES
                for f in self.validation_failures
            )
            and bool(self.validation_failures)
        )


_TRUST_ONLY_FAILURE_CODES = {
    "signingCredential.untrusted", "signingCredential.expired", "signingCredential.revoked",
}
