+++
title = "Architecture"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "Five provers, one verifier harness, the gates, and the parts that are planned. Each is labelled by evidence level."
weight = 10
+++

The [architecture explorer](/attestgate/explorer/) draws this page and labels each component, connection and step.
This page is the same content as text.

> **Correction, 24 December 2026.** The rows "Claims logic" and "Owner's checker" and the paragraph on the two kinds of token were changed. The claims logic is not one program, and the gate 1 part of it did not check everything the old row listed. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

## Parts

| Part | What it is | Label |
|---|---|---|
| STM32H573 prover | STM32H573I-DK running the Aegis TF-M images, ML-DSA-65 key derived in the chip. Emits COSE evidence with a nested PSA token | L |
| RW612 prover | NXP FRDM-RW612 running the Aegis Prover SDK. Key derived by the chip's secure element | L |
| Zynq UltraScale+ prover | Trenz TE0807 with the Aegis trusted application under OP-TEE. Six measured boot components | L |
| Nexys 4 soft root of trust | NEORV32 RISC-V core in the XC7A100T fabric running the same SDK core, variants A, B, C, variant A also emits COSE evidence | A and C: L, B: P |
| Live verifier | Script that asks a board for quotes and checks them with OpenSSL ML-DSA-65 and its own claims checks | L |
| Stock go-cose | Veraison COSE library, ML-DSA branch at commit b0d74ef, signature and structure only | V, L for the live STM32 and fabric tokens |
| Claims logic | Our code, one check in gate 1 and a separate one in each live script: algorithm, type, key id, profile, nonce, binding, expiry, measurements, versions, replay cache. Only the STM32 live script checked the nested token. The gate 1 check was found incomplete on 24 December 2026 and corrected the same day | V, L on live tokens |
| Owner's checker | Earlier Aegis evidence checker, run as a cross-check, unmodified in the run of 20 December. Since 24 December 2026 the gate uses a corrected copy that shares checks with the claims logic | V |
| Synthetic vector packs | Three packs of COSE_Sign1 evidence with a public test seed | V |
| Gate 1 | The 45-case attack matrix | V |
| Gate 2 | The timing gate on the soft core | L |
| STM32 timing checks | The gate 2 method on the Cortex-M33, first from SRAM with TF-M halted (core level), then inside the secure partition with the instruction cache invalidated before each measured window (option B2) | L |
| CI gates and evidence bundle | Five gates re-run from stored evidence with one command, with self tests | V |
| Veraison services | Appraisal | P |
| PolarFire SoC Linux gateway | Gateway of the earlier Aegis project with a software key. Signs no evidence here | not a root |
| PolarFire fabric signer | NEORV32 with the Nexys 4 boot ROM and prover next to the security platform, reached by an APB byte pipe. Simulated, built on a PC and run on the board on 21 December 2026: 10 of 10 tokens accepted, 18 of 18 attacks rejected, one board, with repeat runs | L, S, V |

## Two kinds of token

Three roots emit COSE evidence. The STM32H573, the variant A soft core and the PolarFire fabric signer answer `PQEAT <nonce>` with a COSE_Sign1 EAT
(algorithm -49, ML-DSA-65, deterministic CBOR), made by the Aegis SDK's own encoder. The STM32 token is 4048 bytes and
nests a PSA token from TF-M. The soft-core and PolarFire tokens are 3,612 bytes each. All go through the stock library and the claims check of their live script
(label L, see [the live roots](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r01-the-live-roots/)
and [the fabric root](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/)).

The RW612 and the Zynq UltraScale+ answer only the older Aegis line protocol: `PQKEY` returns the 1952-byte public key
and `PQCHAL <nonce>` returns the claims and a 3309-byte ML-DSA-65 signature over a domain label and the claims. That is
not COSE, so they are checked with OpenSSL ML-DSA and our claims logic only. COSE evidence from them is not produced (P).
Gate 1 uses the COSE_Sign1 tokens of the three synthetic packs.

## One live check

1. The verifier draws a fresh random 32-byte nonce and sends `PQEAT` or `PQCHAL`.
2. The prover builds its claims (profile, challenge, measurements), signs them and replies.
3. The verifier checks the signature with an implementation that is not the device's, then the challenge, the
   profile, the measurements and the key against reference values, and a replay cache.
4. Any failure rejects the token. The devices do not detect replays. They sign any nonce.

## Where the roots differ

The STM32H573 and the RW612 derive their key in the chip, but their firmware or bootloader reports its own
measurement. The Zynq UltraScale+ reports six boot components measured during boot. How its key is bound to the
chip was not checked here. On the soft core, variant A makes the boot ROM measure the image and derive the key from the
measurement, so a changed image gets another key. The secret it starts from is a development constant. The PolarFire
fabric signer binds its key to the measured image as well, and ran live once on one board ([the signer](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r03-polarfire-signer/)). See
[the live roots](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r01-the-live-roots/).
