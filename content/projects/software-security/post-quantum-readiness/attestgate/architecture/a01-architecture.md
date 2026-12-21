+++
title = "Architecture"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "Two provers, one verifier harness, two gates, and the parts that are planned. Each is labelled by evidence level."
weight = 10
+++

The [architecture explorer](/attestgate/explorer/) draws this page and labels each component, connection and step.
This page is the same content as text.

## Parts

| Part | What it is | Label |
|---|---|---|
| RW612 prover | NXP FRDM-RW612 running the Aegis Prover SDK; key in the vendor secure element | L |
| Nexys 4 soft root of trust | NEORV32 RISC-V core in the XC7A100T fabric running the same SDK core; variants A, B, C; variant A also emits COSE evidence | A and C: L; B: P |
| Live verifier | Script that asks a board for quotes and checks them with OpenSSL ML-DSA-65 and its own claims checks | L |
| Stock go-cose | Veraison COSE library, ML-DSA branch, pinned commit; signature and structure only | V; L for the live fabric tokens |
| Claims logic | Our code: algorithm, type, key id, profile, nonce, binding, expiry, measurements, versions, replay cache | V |
| Owner's checker | Earlier Aegis evidence checker, run unmodified as a cross-check | V |
| Synthetic vector packs | Three packs of COSE_Sign1 evidence with a public test seed | V |
| Gate 1 | The 45-case attack matrix | V |
| Gate 2 | The timing gate on the soft core | L |
| Veraison services, SecureBench CI | Appraisal and release pipeline | P |
| PolarFire fabric signer, STM32 prover | Planned further roots | D |

## Two kinds of token

The RW612 and the soft core answer the older Aegis line protocol: `PQKEY` returns the 1952-byte public key and
`PQCHAL <nonce>` returns the claims and a 3309-byte ML-DSA-65 signature over a domain label and the claims. That is
not COSE. Gate 1 uses the COSE_Sign1 evidence tokens of the three synthetic packs.

The gap between the two is **closed for the fabric core** and **open for the RW612**. The variant A soft core answers a
further command, `PQEAT <nonce>`, with a 3,634-byte COSE_Sign1 EAT (algorithm -49, ML-DSA-65, deterministic CBOR),
made by the Aegis SDK's own encoder, the one used by the other Aegis COSE builds. Ten fresh tokens from the live
board were accepted (label L, see [the fabric root](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/)).
The RW612 build in this project answers only the legacy format; COSE evidence from it is not produced (P).

## One live check

1. The verifier draws a fresh random 32-byte nonce and sends `PQCHAL` (or `PQEAT` to the fabric core).
2. The prover builds its claims (profile, challenge, one measurement), signs them and replies.
3. The verifier checks the signature with an implementation that is not the device's, then the challenge, the
   profile, the measurement and the key against reference values, and a replay cache.
4. Any failure rejects the token. The device itself does not detect replays; it signs any nonce.

## Where the two roots differ

The RW612 key is in a vendor element and the firmware measures itself. On the soft core, variant A makes the boot ROM
measure the image and derive the key from the measurement, so a changed image gets another key; the secret it starts
from is a constant that is public. See [the two live roots](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r01-the-two-live-roots/).
