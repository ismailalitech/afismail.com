+++
title = "The two live roots of trust"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "A live quote from the RW612 verified by an independent ML-DSA implementation with 17 of 17 offline checks as expected, and the FPGA soft core as the second root."
weight = 10
+++

Evidence level: **L** for the live runs, **V** for the offline checks on the saved tokens.

## Root 1: NXP FRDM-RW612

A live run on 20 December 2026 sent six valid requests to the board: two `PQKEY` and four `PQCHAL` with fresh random
32-byte nonces, one second apart. One nonce was used twice on purpose. Nothing malformed or fuzzed was sent.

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

### Limits of root 1

- The replay, stale and challenge checks are the verifier's logic, not device behaviour.
- The firmware computes its own measurement and there is no secure boot, so modified firmware could report the good
  hash. This was not tested.
- The format is the older detached signature, not COSE, and the claims have no expiry, so freshness rests on the nonce. COSE evidence from this board is not produced here (P); only the fabric root does it.
- No negative input was sent to the device, by rule.

## Root 2: NEORV32 in the Nexys 4 fabric

A RISC-V soft core in the XC7A100T runs the unchanged Aegis SDK core with mldsa-native and mlkem-native v2.0.0. It
speaks the same line protocol through a serial bridge, so the same verifier code checks it. Details, the variants and
the honest limits are on the [next page](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/).
Live result for variant C: the gate passes with 4 tokens in 6 requests, a stable key, and different signatures for one
repeated nonce, because signing is hedged with the on-chip random source. The measurement is the SHA-256 of the
60,736-byte firmware image. Variant A additionally produced live COSE evidence that a stock library verifies (L).
