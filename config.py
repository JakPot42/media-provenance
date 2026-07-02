"""config.py — constants and framing text. No logic.

MANDATORY FRAMING: this tool checks media for C2PA (Coalition for Content
Provenance and Authenticity) provenance metadata. It is NOT a deepfake
detector, implements no detection model, and makes no authenticity
claims about pixel content. See README.md.
"""
from __future__ import annotations

import os

DEMO_MODE = os.environ.get("DEMO_MODE", "True") == "True"
CLAUDE_MODEL = "claude-haiku-4-5-20251001"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIXTURES_DIR = os.path.join(BASE_DIR, "fixtures")
DEMO_ASSETS_DIR = os.path.join(BASE_DIR, "demo_assets")

DEMO_CERT_PATH = os.path.join(FIXTURES_DIR, "es256_certs.pem")
DEMO_KEY_PATH = os.path.join(FIXTURES_DIR, "es256_private.key")

# ---------------------------------------------------------------------------
# The single most important string in this project. Printed on every CLI
# command, not just when metadata is absent -- absence of C2PA metadata is
# the overwhelming default state of real-world media today, and this tool
# must never let that default read as suspicious.
# ---------------------------------------------------------------------------
SCOPE_DISCLAIMER = (
    "This tool checks whether media carries C2PA (Coalition for Content "
    "Provenance and Authenticity) provenance metadata and, if present, "
    "whether its cryptographic signature is internally consistent. "
    "It is NOT a deepfake detector. It implements no detection model and "
    "makes NO claim about whether pixel/video content is authentic, "
    "AI-generated, or manipulated."
)

ABSENCE_DISCLAIMER = (
    "No C2PA metadata found. This is NORMAL, not suspicious: as of this "
    "tool's research (2026), most real-world photos and videos -- "
    "including nearly everything captured on older cameras/phones or "
    "shared through platforms that strip metadata -- have no C2PA "
    "manifest at all. Absence of provenance metadata is NOT evidence "
    "that content is fake, manipulated, or AI-generated. It only means "
    "this file wasn't produced or edited by a C2PA-aware tool, or that "
    "metadata was stripped somewhere along the way."
)

# ---------------------------------------------------------------------------
# C2PA adoption context (researched, cited) -- surfaced alongside the
# absence disclaimer so it isn't just an assertion.
# ---------------------------------------------------------------------------
ADOPTION_CONTEXT = [
    "C2PA 2.x (Content Credentials) is backed by Adobe, Microsoft, Intel, "
    "ARM, Truepic, the BBC, and others via the Coalition for Content "
    "Provenance and Authenticity (c2pa.org).",
    "Adoption in 2026 is real but partial: Adobe's Content Credentials "
    "(Photoshop, Firefly), some Leica/Sony/Nikon/Canon camera workflows, "
    "OpenAI and Google AI-image provenance signals, and some newsroom "
    "pipelines (Content Authenticity Initiative members) attach C2PA "
    "manifests. The large majority of images and video online -- "
    "especially anything older, screenshotted, re-encoded, or passed "
    "through a platform that strips metadata -- still carry none.",
    "A C2PA manifest can also be intentionally or incidentally stripped "
    "after creation (re-saving, screenshotting, some social platforms' "
    "upload pipelines), so even content that WAS signed at capture may "
    "arrive with no manifest.",
]

# ---------------------------------------------------------------------------
# Human-readable labels for common C2PA action codes and digital source
# types, used to build the plain-language explanation without needing an
# LLM call for the parts that are just a lookup table.
# ---------------------------------------------------------------------------
ACTION_LABELS = {
    "c2pa.created": "created",
    "c2pa.opened": "opened for editing",
    "c2pa.edited": "edited",
    "c2pa.placed": "had another asset placed into it",
    "c2pa.removed": "had content removed",
    "c2pa.resized": "resized",
    "c2pa.color_adjustments": "color-adjusted",
    "c2pa.filtered": "filtered",
    "c2pa.cropped": "cropped",
    "c2pa.converted": "format-converted",
    "c2pa.published": "published",
    "c2pa.transcoded": "transcoded",
}

DIGITAL_SOURCE_TYPE_LABELS = {
    "http://cv.iptc.org/newscodes/digitalsourcetype/digitalCapture": "a digital camera capture",
    "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia": "AI/algorithmically generated",
    "http://cv.iptc.org/newscodes/digitalsourcetype/compositeWithTrainedAlgorithmicMedia": "a composite including AI-generated elements",
    "http://cv.iptc.org/newscodes/digitalsourcetype/algorithmicMedia": "algorithmically generated",
    "http://cv.iptc.org/newscodes/digitalsourcetype/humanEdits": "human-edited",
    "http://cv.iptc.org/newscodes/digitalsourcetype/negativeFilm": "a scanned film negative",
    "http://cv.iptc.org/newscodes/digitalsourcetype/positiveFilm": "a scanned film positive",
    "http://cv.iptc.org/newscodes/digitalsourcetype/print": "a scanned print",
}

# Validation result codes that specifically indicate the signing
# certificate's identity is not backed by a trusted root -- distinct from
# whether the cryptographic signature/hash itself is internally consistent.
UNTRUSTED_CERT_CODES = {"signingCredential.untrusted", "signingCredential.expired", "signingCredential.revoked"}
