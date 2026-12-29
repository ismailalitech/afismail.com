+++
title = "Verifier notes"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "What the stock go-cose library covers (signatures only), what the claims logic adds, and what Veraison would need before it could appraise ML-DSA evidence."
weight = 30
+++

Evidence level: **V**. Notes from 20 December 2026, host only, with the live results of 21 December added.

> **Correction, 24 December 2026.** This page said that the claims logic adds "everything that a valid signature does not guarantee". That was not true. A review inside this project on 24 December 2026 found checks that the gate 1 code did not make. The section "What the claims logic adds" is rewritten. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

## The stock library covers signatures only

- COSE identifiers from RFC 9964: ML-DSA-44 is -48, ML-DSA-65 is -49, ML-DSA-87 is -50. The key type for a public key
  is AKP (7).
- go-cose pull request 235 ("add support for RFC 9964") was a draft when these notes were written. It is stacked on a pull request that moves to Go 1.27,
  and uses the Go 1.27 standard library ML-DSA. On 29 December 2026 it is no longer a draft, but it is not merged, so the results are pinned to commit b0d74ef. The branch has
  moved since, and the results are tied to b0d74ef. Verification
  is pure ML-DSA with an empty context, which matches the Aegis tokens.
- With that branch an unchanged Aegis evidence token (tagged COSE_Sign1, algorithm -49, key id, type header) decoded and
  verified: the library reads the algorithm from the protected header, builds a verifier from the key and verifies.
  Its claims are not looked at. The decoded claims were the nonce, instance id, profile, submodules and intended use.
- Veraison's `ear` library, with the branch substituted, verified the signature of an Aegis attestation result and
  parsed on until the expiry check, where it stopped because the vector was stale.

## On the live tokens

Label **L**. The same stock library, with the same commit b0d74ef and an empty context, accepted 12 of 12 COSE_Sign1
tokens from the STM32H573 (and 2 more after a reset) and 10 of 10 from the fabric root of trust on the Nexys 4. On each
board it rejected 14 of 18 attacks on its own (signature and structure level). The other four, which have a valid
signature, were rejected only by our claims logic: a re-sign with the attacker's own key and key id, the algorithm in
the unprotected header, a stale nonce and a replay. For the STM32 the same library also checked the ES256 signature of
the nested PSA token, under a reference key that we pin. That key is TF-M's published development key, so anyone can
forge the nested token (see [the limits](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/)). Details and limits are on
[the live roots](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r01-the-live-roots/) and
[the fabric root](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/).

## What the claims logic adds

Checks that a valid signature does not give: which algorithm is allowed, that the key id is the thumbprint of
the key, that the profile is the expected one, that the nonce is the challenge, the binding between instance id and
key, expiry, measurements and versions against reference values, and replay. Gate 1 shows 18 cases, and each live COSE
board 4, where this is the only layer that rejects. It is our own code, so it is the part that most needs review.

The list was not complete when these results were published. A review inside this project on 24 December 2026 found that
the gate 1 code did not check the nested platform token (signature, nonce, lifecycle, profile, signer), the platform
profile or the form of the reference, and that it accepted unknown claims. The gate 1 code was corrected the same day.
The claims logic is also not one program. Gate 1 has one check and each live script has its own, and only the STM32 live
script checked the nested token. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

## What is not done

- Veraison's PSA scheme is not unchanged for these tokens. It expects PSA claim labels and a CoRIM-provisioned trust
  anchor, and RFC 9783 defines no ML-DSA profile, so any post-quantum PSA token is a profile extension. A scheme plugin
  or a custom profile would be needed. Appraisal by Veraison services is **P**: not done, and not claimed.
- A stock library at the COSE layer is a weaker claim than "a stock verifier appraises the evidence". The honest
  statement is: the signature is checked by a library the author did not write. The claims logic is the author's.
- The owner's earlier checker is a cross-check only, because the same author wrote it. Since 24 December 2026 the gate
  runs a corrected copy of it that shares checks with the claims logic, so its agreement on those checks is not a second opinion.
- The pull request may change before it merges. The pin protects the results, not the future.
## Review of the pull request

Instead of a competing pull request, this project reviewed the open one. On 21 December 2026 a review comment was
posted on [go-cose pull request 235](https://github.com/veraison/go-cose/pull/235#issuecomment-7901951400). It
reports tests against the branch, including three public-key-only ML-DSA-65 vectors from the Aegis project, and one
open point: the signer still accepts only the standard library's ML-DSA private key type and not a generic
`crypto.Signer`, as used by hardware keys. The tests and a suggested fix are on a public fork branch,
[mldsa-review-tests](https://github.com/ismailalitech/go-cose/tree/mldsa-review-tests).

What happened next, all public (updated on 29 December 2026):

- The author of pull request 235 updated the branch and said the review points were incorporated. The re-run at commit
  7923d55 showed that the generic `crypto.Signer` path now works and that the Aegis vectors and the negative cases
  (wrong key, changed signature, changed payload and header, swapped algorithm) pass. The FIPS point was deferred by
  the author. The branch moved on after that. On 22 December the full test suite of the library
  passed on the head eedb3de. The live and gate results of this project were not repeated on it.
- The author asked for the vectors in the library's own conformance format. They were sent as
  [go-cose pull request 238](https://github.com/veraison/go-cose/pull/238): three verify-only ML-DSA-65 vectors with
  public keys only and three negative vectors (wrong key, a flipped signature bit, a flipped payload bit), with no
  library code change. It was approved in review. The author of 235 then took the vectors into
  that pull request and closed 238 on 21 December.
- Tests for the error paths of the signer, the verifier and the AKP keys were sent as
  [go-cose pull request 239](https://github.com/veraison/go-cose/pull/239). They were taken into 235 as well, and 239 was closed
  on the same day.

Pull request 235 is open and not merged, with changes requested in review. Whether the tests end up in the library is up to the maintainers.
