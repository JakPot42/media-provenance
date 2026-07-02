"""build_demo_assets.py — one-time script that builds the three demo
images checked into demo_assets/, using the REAL c2pa-python SDK to sign
(not a hand-rolled or fabricated manifest):

  no_provenance.png   -- an ordinary image with NO C2PA manifest at all.
                          This is the overwhelming real-world default --
                          see config.ABSENCE_DISCLAIMER.
  signed_demo.png      -- the same image, with a real C2PA manifest
                          embedded and cryptographically signed (ES256)
                          using the official C2PA test fixtures
                          (fixtures/es256_certs.pem, a publicly known
                          TEST-ONLY certificate chain -- see fixtures/README.md).
                          Signature and content hash are both valid;
                          the certificate itself is untrusted (it isn't
                          chained to a real trust anchor), which is the
                          expected, correct result for a test cert.
  tampered_demo.png    -- signed_demo.png with one byte flipped in the
                          pixel data AFTER signing, to demonstrate real
                          tamper detection (assertion.dataHash.mismatch).

Run once: `python build_demo_assets.py`
"""
from __future__ import annotations

import io
import os

import c2pa
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from PIL import Image

from config import DEMO_ASSETS_DIR, DEMO_CERT_PATH, DEMO_KEY_PATH


def _make_plain_png() -> bytes:
    img = Image.new("RGB", (128, 128), color=(90, 140, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _callback_signer(key_pem: bytes):
    def _sign(data: bytes) -> bytes:
        private_key = serialization.load_pem_private_key(key_pem, password=None, backend=default_backend())
        return private_key.sign(data, ec.ECDSA(hashes.SHA256()))
    return _sign


def build(out_dir: str = DEMO_ASSETS_DIR) -> dict[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    no_provenance_path = os.path.join(out_dir, "no_provenance.png")
    signed_path = os.path.join(out_dir, "signed_demo.png")
    tampered_path = os.path.join(out_dir, "tampered_demo.png")

    plain_bytes = _make_plain_png()
    with open(no_provenance_path, "wb") as f:
        f.write(plain_bytes)

    with open(DEMO_CERT_PATH, "rb") as f:
        certs = f.read()
    with open(DEMO_KEY_PATH, "rb") as f:
        key = f.read()

    signer = c2pa.Signer.from_callback(
        callback=_callback_signer(key),
        alg=c2pa.C2paSigningAlg.ES256,
        certs=certs.decode(),
        tsa_url=None,
    )

    manifest = {
        "claim_generator_info": [{"name": "Media Provenance Verification Tool (portfolio demo)", "version": "1.0"}],
        "title": "signed_demo.png",
        "format": "image/png",
        "assertions": [
            {
                "label": "c2pa.actions",
                "data": {
                    "actions": [
                        {
                            "action": "c2pa.created",
                            "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/digitalCapture",
                        }
                    ]
                },
            },
        ],
    }

    builder = c2pa.Builder(manifest)
    with open(no_provenance_path, "rb") as src, open(signed_path, "wb") as dst:
        builder.sign(signer, "image/png", src, dst)

    with open(signed_path, "rb") as f:
        data = bytearray(f.read())
    data[len(data) - 50] ^= 0xFF
    with open(tampered_path, "wb") as f:
        f.write(data)

    print(f"wrote {no_provenance_path} ({len(plain_bytes)} bytes, no manifest)")
    print(f"wrote {signed_path} ({os.path.getsize(signed_path)} bytes, signed)")
    print(f"wrote {tampered_path} ({os.path.getsize(tampered_path)} bytes, tampered after signing)")

    return {"no_provenance": no_provenance_path, "signed": signed_path, "tampered": tampered_path}


if __name__ == "__main__":
    build()
