+++
title = "Gate 1: the attack matrix"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "45 cases on three synthetic packs, all decided as expected, no accepted attack, and the 18 cases that only our claims logic rejects."
weight = 10
+++

Evidence level: **V**. Host only, no board. Re-run with `make gate` in the `gates` folder.

## What is stock and what is ours

| Layer | What | Who wrote it | What it checks |
|---|---|---|---|
| 1 | go-cose, ML-DSA branch of pull request 235, pinned to commit b0d74ef, Go 1.27.4 | Stock library, not merged upstream | COSE_Sign1 structure, the algorithm from the protected header, key and algorithm match, the ML-DSA-65 signature. Nothing about claims. |
| 2 | Claims logic | Ours | Algorithm policy (-49 only), type, key id equals the key thumbprint, profile, nonce equals the expected challenge, instance binding, expiry, measurements and versions against reference values, replay cache |
| 3 | The earlier Aegis evidence checker, unmodified | The author | Cross-check only, not part of the decision |

A token is accepted only if layers 1 and 2 both accept. The branch has moved since: on 21 December its head was
a475a9d. The results are tied to b0d74ef, which is vendored in the evidence bundle.

## Result

![Table of 15 cases for each of three synthetic packs: controls accepted, 21 rejected by the stock signature layer, 18 rejected by our claims logic, none accepted](/attestgate/attack-matrix.svg)

The figure is drawn by `docs/make_figures.py` from the gate result file.

- 45 cases, 45 decided as expected, the rejecting layer as expected in 45, the cross-check agreeing in 45.
- Six cases of verifier-signed attestation-result expiry: 6 of 6.
- Accepted attacks: none. The two positive controls on each pack are accepted, the matrix gives identical verdicts
  when run twice, and the negative control is rejected the same way each time.
- **18 cases pass the stock library** because the signature is valid, and are rejected only by the claims logic: for
  each pack a replayed token, a re-signed changed measurement, a stale nonce, a replay against a new challenge, an
  added expiry in the past, and a lowered version.

The 15 cases per pack are: genuine, replay_duplicate, resign_control, neg_sig_bitflip, truncated_100, truncated_half,
claim_measurement_orig_sig, claim_measurement_resigned, wrong_key, alg_downgrade_es256, alg_none, stale_nonce,
replay_new_challenge, expired_exp, rollback_version. The packs are `pq-eat`, `rw612-tfm-eat` and one for the Zynq UltraScale+ endpoint.

## The same split on live tokens

Label **L**. Two boards emitted real COSE tokens, and an 18-attack set was run on the PC against the saved tokens with
the same two layers. On both the split is the same: 14 rejected by the stock library alone, 4 only by our claims logic,
none accepted.

| Board | Genuine tokens accepted | Attacks rejected |
|---|---|---|
| STM32H573 (TF-M, nested PSA token) | 12 of 12, and 2 of 2 after a reset | 18 of 18 |
| Nexys 4 soft core, variant A | 10 of 10 | 18 of 18 |

On the STM32 two more cases changed the nested token under a key treated as enrolled. Only our check of the nested
signature rejected them. The nested key is TF-M's public development key, so these two cases test our parsing, not a
protection. The two boards in the older quote format were checked with their own sets: 17 of 17 cases on
the RW612 and 20 of 20 on the Zynq UltraScale+. All of this is separate from the 45 cases above, which use synthetic
packs. See [the live roots](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r01-the-live-roots/)
and [the fabric root](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/).

## Caveats

- The packs are synthetic golden vectors. The re-signing attacks use the golden device seed, which is public. This
  tests the claims logic, not any real device.
- Evidence tokens carry no expiry claim in the Aegis profile. The expiry attack adds one and re-signs. The owner's
  checker rejects it as an unknown claim. Expiry of the verifier-signed result is tested separately.
- The packs have no security counter, so rollback is modelled as an older component version against a reference
  version. For `pq-eat` the version is in a nested token whose inner signature this gate does not check.
- The owner's checker cannot see reference values, so it accepts the re-signed measurement and the rollback by design.
- Replay protection is a cache in our logic. The signature layer cannot see it.
- Veraison appraisal is not used.
