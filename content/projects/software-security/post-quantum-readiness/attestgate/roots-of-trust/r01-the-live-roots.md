+++
title = "The live roots of trust"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "Five roots signed ML-DSA-65 evidence live: an STM32H573 with COSE evidence checked by a stock library, an RW612 and a Zynq UltraScale+ in the older quote format, the Nexys 4 soft core and the PolarFire fabric signer (one board, repeat runs, on its own page). What each run showed and where the trust stops."
weight = 10
+++

Evidence level: **L** for the live runs, **V** for the offline checks on the saved tokens. Every board ran the Aegis
Prover SDK core from the earlier project. Only valid requests with fresh random 32-byte nonces were sent to the boards,
except one nonce sent twice on purpose to the RW612 and to the Zynq UltraScale+, at least one second apart. Nothing malformed or fuzzed was sent to any device: every attack below was run on the PC
against saved real tokens.

> **Correction, 24 December 2026.** The claims check behind the live COSE result of the STM32H573 on this page is a separate check in the live script, not the gate 1 code. A review inside this project on 24 December 2026 found the gate 1 claims logic incomplete. The check of the live script was not tested in that review and was not changed. The 18 attacks are a fixed list, not a measure of coverage. The results below are those of the stored run of 21 December. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

| Board | Where the key lives | Evidence format | Live result |
|---|---|---|---|
| STM32H573I-DK | Derived in the chip, under TF-M | COSE_Sign1 EAT | 12 of 12 accepted, 18 of 18 attacks rejected |
| NXP FRDM-RW612 | Derived by the chip's secure element | Older quote format | 17 of 17 checks as expected |
| Zynq UltraScale+ (TE0807) | A trusted application under OP-TEE | Older quote format | 20 of 20 checks as expected |
| Nexys 4 soft core | Derived from a development constant and the image measurement | COSE_Sign1 EAT and the older format | 10 of 10 accepted, 18 of 18 attacks rejected |

The PolarFire SoC Linux gateway is not in this table. It was the gateway of the Aegis project, with its signing key in
software. A signer inside its fabric ran on the real board on 21 December 2026 and passed the same live gate: 10 of 10
tokens accepted and 18 attacks rejected, one board, with repeat runs. Its page is separate because it was added later and
holds more detail, see
[the PolarFire signer](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r03-polarfire-signer/). Every verdict on this page was computed on a Linux PC.

## STM32H573I-DK: COSE evidence from TF-M

Label **L**, 21 December 2026. The board was provisioned with TrustZone and the Aegis TF-M images from the earlier
project (the secure image and the prover in the non-secure world), then asked over its serial console.

- The command `PQEAT <nonce>` returns a COSE_Sign1 EAT of 4048 bytes, signed with ML-DSA-65 (algorithm -49). It nests
  the TF-M PSA attestation token, which is signed with ES256.
- 12 of 12 fresh tokens, and 2 more after a reset, were accepted by the stock go-cose library, by a stock ES256 check
  of the nested token, by our claims logic and by the owner's earlier checker. Each answer took 0.84 to 1.13 s.
- The public key was the same at the start, after 12 requests and after a reset. It is also the key recorded for this
  board in November, before its flash was fully erased and rewritten, which fits a key derived from the chip and not
  stored in flash.
- The two measurements in the nested token, for the secure and the non-secure image, equal the hashes computed from
  the image files on the PC, also after the reset.

### Attacks on the live STM32 tokens: 18 of 18 rejected

The split is the same as on the fabric root. The stock library alone rejects 14: three flipped signature bits, two
truncations, a trailing byte, a changed measurement or nonce (outer or nested) with the old signature, a wrong key, a
re-sign under the enrolled key id, and algorithm ES256, ML-DSA-44 or none. Only our claims logic rejects 4: a re-sign
with the attacker's own key and key id, the algorithm in the unprotected header, a stale nonce and a replay. The
owner's checker has no replay cache and accepted the replay, as designed.

Two further tests treated the attacker's key as the enrolled one, so that the outer signature is valid, and changed
the nested measurement or the nested nonce. Only our check of the nested ES256 signature rejected them. The stock
library and the owner's checker accepted both. Because the nested key is public (see the limits below), these two
tests show that our logic checks the nested token, not that it protects anything.

### Limits of the STM32 result

- The nested PSA token is signed with TF-M's published development attestation key, the same on every board, so
  anyone can forge it. Its boot seed is a constant. Only the ML-DSA-65 signature ties the evidence to this chip. The
  stock ES256 check and the two nested-token tests show that our logic parses and checks the nested token, not that it
  is authentic. The earlier [Aegis page on the STM32](/projects/fpga-soc/microchip-polarfire-soc/aegis/attesting-an-endpoint/a04-attest-the-stm32/) gives the detail. The claims
  in the nested token are values the secure world reports, not facts measured by the verifier.
- The measurements are what TF-M's bootloader recorded. This run does not prove that the running code equals them.
- Freshness rests on the nonce. Hedged signing was not checked on this board.
- Of three STM32H573 boards on the bench, only this one could be used.

## NXP FRDM-RW612

A live run on 20 December 2026 sent six valid requests: two `PQKEY` and four `PQCHAL`. One nonce was used twice on
purpose.

- The ML-DSA-65 signature, pure mode with an empty context, over the domain label and the claims verified on the first
  saved quote and on all fresh quotes. The verifier is Python with `cryptography` (OpenSSL), so it shares no code with
  the device's mldsa-native.
- The claims name the profile `aegis-rw612-els-v1`, carry the challenge that was sent and hold one measurement.
- The public key is stable across both `PQKEY` requests and equals the fingerprint published in the Aegis README of
  18 November.
- Sending the same nonce twice makes the device sign twice: claims are identical, signatures differ (hedged signing),
  both valid.

### Offline checks on the saved real tokens: 17 of 17 as expected

Rejected: replay (cache), a token for another challenge, a stale token for a new challenge, three flipped signature
bits, a zeroed measurement, a changed profile, one raw claim bit flipped, a signature without the domain label, the
release hash as reference value, a wrong device key. Accepted: fresh quotes and a stateless re-check of the second
same-nonce reply.

### A finding about the reference value

The measurement the device reports equals the SHA-256 of the first 146308 bytes of a read-only flash dump. The
released image of the same length hashes differently. They differ only in the first 1024 bytes: 0x00 in the release
file, 0xFF in flash (an unprogrammed header area). The configuration block at 0x400 and every later byte are
identical. It is not tampering, but a verifier that took its reference from the release hash would have rejected this
board. The reference value must be the flash-region hash, or the release process must say that the first 1 KB is 0xFF
in flash.

### Limits of the RW612 result

- The replay, stale and challenge checks are the verifier's logic, not device behaviour.
- The firmware computes its own measurement and there is no secure boot, so modified firmware could report the good
  hash. This was not tested.
- The format is the older detached signature, not COSE, and the claims have no expiry, so freshness rests on the
  nonce. COSE evidence from this board is not produced (P).

## Zynq UltraScale+ (TE0807 on a TEBF0808 carrier)

Label **L**, 21 December 2026. The board booted the Aegis OP-TEE card of the earlier project. The Aegis trusted
application in OP-TEE signs the quote. A Linux service passes requests over the bench network. About 16 valid
`PQKEY` and `PQCHAL` requests were sent.

- The ML-DSA-65 signature over the domain label and the claims verified with OpenSSL, independent of the device code.
- The public key was the same in every request and equal to the key in the earlier project's records.
- The same nonce twice gave identical claims and different signatures (hedged signing).
- The quote lists six measured boot components: the platform management firmware, the first-stage bootloader, two
  parts of TF-A, OP-TEE and U-Boot. All six digests were recomputed on the PC from the boot image on the card:
  **6 of 6 match**. The quote has no measurement of the programmable logic, the kernel or the root file system.
- 20 offline cases on the live quotes gave the expected verdict: fresh quotes accepted, replays, other challenges,
  flipped signature bits, a zeroed or changed measurement, a missing component, a changed profile, a flipped claim
  bit, a missing domain label, a stale token and a wrong key rejected.

Limits: the format is the older quote, and the board does not answer `PQEAT`, so the stock COSE library does not apply.
How the key is bound to the chip was not checked in this run, and it did not exclude a development key that is
the same on every chip. The result shows a stable key and measurements that
match the card, not a hardware-protected key. No endorsement of the key was checked. Two bugs in the gate script were
found in the first run and fixed before the second. They were in our script, not in the board.

## The soft core in the Nexys 4 fabric

A RISC-V soft core in the XC7A100T runs the unchanged Aegis SDK core with mldsa-native and mlkem-native v2.0.0. It
speaks the same line protocol through a serial bridge, so the same verifier code checks it. Variant A also emits COSE
evidence that a stock library verifies (L). Details, the variants and the honest limits are on the
[next page](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/).
