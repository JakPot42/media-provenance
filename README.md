# Media Provenance Verification Tool

> **This is a content PROVENANCE checker, not a deepfake detector.** It
> implements no detection model and makes no claim about whether an
> image or video is authentic, AI-generated, or manipulated. It only
> checks whether a file carries [C2PA](https://c2pa.org) (Coalition for
> Content Provenance and Authenticity) metadata, and if so, whether that
> metadata's cryptographic signature is internally consistent. **Most
> real content today has no C2PA metadata at all — absence is never
> treated as evidence of anything.**

CLI tool. No web deploy (Render is full at 25/25 — see portfolio CLAUDE.md).

---

## Why This Framing Matters

"Detect deepfakes via ML" is a research-lab-scale trap this portfolio has
avoided before (SCOTUS Analyzer, project 25, was built to be strictly
descriptive of oral-argument question patterns — never to predict case
outcomes, after that direction was explicitly rejected). Claiming to
detect manipulated media without a real, validated detection model would
be the same overclaim in a much higher-stakes domain. C2PA is different:
it's a real, current, cryptographically verifiable standard for content
*provenance* — who/what claims to have created or edited a file, and
when — which is a checkable fact, not a probabilistic guess. This tool
only ever reports what a C2PA manifest says and whether its signature
checks out. It never looks at pixels.

---

## What It Does

1. Reads a media file with the **real, official [`c2pa-python`](https://github.com/contentauth/c2pa-python)** SDK (the Content Authenticity Initiative's own Python binding for `c2pa-rs`) — no custom manifest parsing.
2. If no C2PA manifest is present, says so plainly and explains why that's normal (see "Absence Is Not Evidence" below) — this is the majority case for real-world media today.
3. If a manifest is present, separates two different questions the SDK itself keeps separate:
   - **Cryptographic consistency** — does the claim signature validate, and does the content hash match what was signed (i.e., was anything changed since signing)?
   - **Certificate trust** — is the signer's certificate chained to a recognized trust anchor?

   A manifest can be cryptographically consistent (untampered) while its
   certificate is untrusted — that's exactly what this tool's own demo
   assets show, using the C2PA project's own test certificate.
4. Produces a plain-language explanation of what the manifest claims (who/what created or edited the file, when, using what tool) — Claude's role here is narrow: it's handed already-computed facts (the two booleans above) and asked to describe them, never to re-judge or contradict them.

---

## Absence Is Not Evidence

Printed on every command, every time, regardless of DEMO_MODE, live mode,
or Claude call success/failure — this is a fixed string in `config.py`,
never generated:

> No C2PA metadata found. This is NORMAL, not suspicious: as of this
> tool's research (2026), most real-world photos and videos — including
> nearly everything captured on older cameras/phones or shared through
> platforms that strip metadata — have no C2PA manifest at all. Absence
> of provenance metadata is NOT evidence that content is fake,
> manipulated, or AI-generated.

Researched adoption context (also always shown alongside it):

- C2PA 2.x ("Content Credentials") is backed by Adobe, Microsoft, Intel,
  ARM, Truepic, the BBC, and others via the Coalition for Content
  Provenance and Authenticity.
- 2026 adoption is real but partial: Adobe Content Credentials
  (Photoshop, Firefly), some Leica/Sony/Nikon/Canon camera workflows,
  OpenAI and Google AI-image provenance signals, and some newsroom
  pipelines attach manifests. The large majority of images and video
  online — anything older, screenshotted, re-encoded, or passed through a
  metadata-stripping platform — still carry none.
- A manifest can also be intentionally or incidentally stripped after
  creation, so even content that *was* signed at capture can arrive with
  no manifest by the time you see it.

---

## Real Cryptography, Not a Simulation

`build_demo_assets.py` doesn't fabricate JSON that looks like a C2PA
manifest — it uses the actual `c2pa-python` `Builder`/`Signer` API to
embed and cryptographically sign (ES256/ECDSA) a real manifest into a
real PNG, using the C2PA project's own published test certificate chain
(`fixtures/es256_certs.pem`, `fixtures/es256_private.key` — sourced
directly from `contentauth/c2pa-python`, explicitly issued by a
"C2PA Test Intermediate Root CA ... FOR TESTING_ONLY", see
`fixtures/README.md`). Three real assets are checked into `demo_assets/`:

| Asset | What it demonstrates |
|---|---|
| `no_provenance.png` | No C2PA manifest at all — the common real-world case |
| `signed_demo.png` | Valid signature + valid content hash, but an **untrusted** certificate (it's a test cert, not chained to a real trust anchor) |
| `tampered_demo.png` | `signed_demo.png` with one byte flipped in the pixel data *after* signing — the SDK correctly reports `assertion.dataHash.mismatch` |

Run `python main.py demo` to see all three verified live.

---

## Architecture

```
config.py               Scope/absence disclaimers (fixed strings, never generated), action/source-type labels
models.py                 ProvenanceResult -- keeps crypto-validity and cert-trust as separate fields
c2pa_reader.py              Wraps the real c2pa-python Reader; the only module that talks to the SDK
build_demo_assets.py         Real C2PA signing via Builder/Signer + the official test fixtures
explain.py                    Plain-language explanation (DEMO_MODE template or live Claude, narrow role)
dashboard.py                    Rich terminal rendering (ASCII-safe -- box.ASCII2, not Unicode box-drawing)
main.py                          Click CLI
fixtures/                         Official C2PA test certificate/key, with attribution + a TEST-ONLY warning
demo_assets/                       The three real signed/unsigned demo files (checked into git)
```

---

## Quick Start

```bash
git clone https://github.com/JakPot42/media-provenance.git
cd media-provenance
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python main.py demo
```

## Commands

```bash
python main.py check path/to/image.jpg              # check one file
python main.py check a.jpg b.png c.mp4               # check several at once
python main.py check path/to/image.jpg --format json # machine-readable (disclaimers included in the JSON too)
python main.py demo                                  # the three bundled real demo assets
python main.py build-assets                          # regenerate the demo assets (real signing)
```

Supported formats are whatever the installed `c2pa-python` SDK supports —
run `python -c "import c2pa; print(c2pa.Reader.get_supported_mime_types())"`
to see the current list; it includes JPEG, PNG, WebP, HEIC/HEIF, TIFF,
MP4, QuickTime/MOV, AVI, WAV, FLAC, and PDF as of this SDK version.

DEMO_MODE=True (default) needs zero API keys — the plain-language
explanation uses a deterministic template. Set `DEMO_MODE=False` with a
valid `ANTHROPIC_API_KEY` for a live Claude narrative; it is still handed
the already-computed crypto/trust facts rather than asked to judge them.

---

## Tests

```bash
python -m pytest -q
# 43 passed
```

Covers: the crypto-consistency-vs-trust distinction in `models.py`,
real SDK reads against all three demo assets (found/not-found/tampered),
the demo asset builder (writes to a temp dir, never mutates the checked-in
assets during that test), the plain-language explainer (including an
explicit check that it never asserts content is "real" or "fake"), and
end-to-end CLI commands — including a check that the absence disclaimer
appears in both table and JSON output, and is null'd out when provenance
*is* found.

---

## Honest Limitations

- This tool does not implement any certificate trust list beyond what the
  `c2pa-python` SDK ships with by default — a real-world deployment would
  need to load a production trust anchor bundle (e.g. the C2PA Trust
  List) for the "certificate trusted" check to mean anything against
  real-world signers rather than just the bundled test cert.
- C2PA metadata describes *claims*, not ground truth — a signer can
  create a manifest that claims anything (e.g., mislabel AI-generated
  content as a camera capture); C2PA's guarantee is that the manifest
  wasn't altered after signing, not that its claims are true. This tool
  reports what the manifest claims, not whether the claim is correct.
- No video-frame-level analysis, no audio analysis, no reverse image
  search — this tool only reads embedded C2PA metadata.
- C2PA adoption figures above are qualitative, sourced from public
  reporting current as of this project's build date — re-verify against
  c2pa.org and the Content Authenticity Initiative before citing a
  specific percentage anywhere.

---

*This tool checks provenance METADATA. It is not a deepfake detector, has
no opinion on pixel authenticity, and absence of metadata is never
evidence of anything.*
