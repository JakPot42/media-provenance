# Test fixtures — NOT for real signing

`es256_certs.pem` and `es256_private.key` are the official C2PA test
fixtures published by the Content Authenticity Initiative in the
`contentauth/c2pa-python` repository (Apache-2.0 / MIT dual license):

https://github.com/contentauth/c2pa-python/blob/main/tests/fixtures/es256_certs.pem
https://github.com/contentauth/c2pa-python/blob/main/tests/fixtures/es256_private.key

The certificate chain is explicitly issued by a "C2PA Test Intermediate
Root CA ... FOR TESTING_ONLY" — it is not chained to any real trust
anchor. This project uses it only to demonstrate real, working C2PA
signing and verification (real cryptography, real manifest structure)
against a locally-generated demo image. It intentionally produces a
`signingCredential.untrusted` result on verification — see the main
README's "Cryptographic validity vs. certificate trust" section for why
that's a feature of this demo, not a bug.

The private key here is public (checked into an open-source test suite)
and must never be used to sign anything you want anyone to trust.
