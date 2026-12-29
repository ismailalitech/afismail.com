+++
title = "AttestGate: post-quantum attestation from live boards, with attack and timing gates"
description = "Evidence signed with ML-DSA-65 by an STM32H5, an NXP RW612, a Zynq UltraScale+, a RISC-V soft core in an FPGA and a signer in a PolarFire fabric, checked by a stock signature library plus our own claims logic, and gated by an attack matrix and a pre-registered timing test. The claim is the combination, not any single piece."
date = '2026-12-21T00:00:00+01:00'
draft = false
weight = 30

[params]
  project = true
  status = "In progress"
  platform = "STMicroelectronics STM32H5, NXP RW612, AMD Zynq UltraScale+, Digilent Nexys 4 (Artix-7) and Microchip PolarFire SoC, checked on a Linux PC"
  problem = "Post-quantum attestation papers show a token format or a benchmark. A release gate needs more: a verifier that does not share code with the prover, a list of attacks it must reject, and a timing test that can fail."
  role = "Everything: the soft root of trust, the firmware ports, the board bring-up, the verifier harness, the gates, the CI checks, the figures and these pages."
  result = "Five boards sign ML-DSA-65 evidence live and pass their gates. The STM32H573 (TF-M), the NEORV32 soft core in the Nexys 4 fabric and a signer in the PolarFire SoC fabric emit COSE_Sign1 evidence: 12 of 12, 10 of 10 and 10 of 10 fresh tokens are accepted by the stock go-cose signature check plus our claims check, and 18 of 18 attacks are rejected on each, 4 of them only by our claims logic. The PolarFire result is one board, with repeat runs. The RW612 and the Zynq UltraScale+ answer the older Aegis quote format: 17 of 17 and 20 of 20 offline checks on their live quotes give the expected verdict. On the soft core, a measured boot derives the key from the image, so one changed byte gives another key. The attack matrix decides all 45 synthetic cases as expected, and none of its 39 attacks is accepted. 18 of them need our claims logic. A review inside the project on 24 December 2026 found attacks outside the matrix that the same gate code accepted, and the code was corrected the same day. The timing gate found the secret-dependent part of ML-DSA-65 signing cycle-exact in 2800 signatures on the soft core, flagged a planted leak 2 of 2 times and passed all four A/A controls. The same method on the STM32H573 core (13,000 signatures from SRAM) is valid and passes, with the planted branch flagged. Five CI gates re-run the acceptance, attack and soft-core timing results from stored evidence and pass, and 55 of 55 self tests show that each gate can fail. The CI figures are from 21 December, with the gate code from before that correction. Limits: the claims are checked by our own logic and by no independent party, the gate 1 claims logic was incomplete when these results were published, the soft-core secret is a development constant, two boards still answer only the older format, the STM32 in-partition timing check starts each measured window from an invalidated instruction cache, so it says nothing about cache-state channels across calls, covers one board and build, and is not a full side-channel evaluation, nothing has been appraised by Veraison, and the PolarFire signer has had no side-channel or timing evaluation."
  hardware = "STM32H573I-DK, NXP FRDM-RW612, Trenz TE0807 (Zynq UltraScale+ XCZU4EG) on a TEBF0808 carrier, Digilent Nexys 4 (XC7A100T), Microchip PolarFire SoC Discovery Kit (MPFS095T)"
  tools = "go-cose ML-DSA branch with Go 1.27, TF-M, OP-TEE, mldsa-native v2.0.0, NEORV32 v1.13.9, GHDL, Vivado, Libero SoC 2026.1, openFPGALoader, pyOCD, STM32CubeProgrammer, Python with cryptography (OpenSSL ML-DSA) and cbor2"
  action = "/resources/attestgate-explorer/"
  action_text = "Explore the architecture"
  parts_note = "Each part states its evidence level: live on hardware, vectors or offline, simulation, design intent, or pending."
  toc = true
+++

> **Correction, 24 December 2026.** Some pages of this project said more about the verifier than had been checked. A review inside this project on 24 December 2026 ran the gate 1 code behind the published 45 of 45 result on three new sets of attacks. It accepted 80 of 207, 163 of 298 and 186 of 341 of them, and it rejected the 10 stored genuine tokens of the fabric root. The sets were written to find gaps, so these counts are not a rate. The gate 1 code was corrected the same day, and the corrected code rejects all three sets. The CI figures on these pages come from the older code, and the claims checks of the live scripts were not part of the review. The pages now say what was checked and what was not. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

> **Correction, 29 December 2026.** Statements on the first STM32 timing test inside the secure partition (option B), on the speed of the PolarFire pipe, on the hosted CI run and on the go-cose pull requests were wrong or out of date and are corrected. No gate verdict changes. See [the list of corrections](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#corrections-of-29-december-2026).

## Overview

AttestGate is a chain of parts that together answer one question: when a device sends signed post-quantum evidence,
how sure can a verifier be, and how do we know the checks themselves work? The parts are five boards that sign with
ML-DSA-65, a verifier made of a stock COSE library and our own claims logic, a matrix of attacks, and a timing test of
the signing code that is pre-registered and has a planted leak to prove that it can fail.

The boards are not equal roots of trust, and the pages say how each one holds its key. The STM32H573 and the
RW612 keep the key in the chip. The Zynq UltraScale+ signs in a trusted application under OP-TEE. The soft core in the
Nexys 4 binds its key to the measured image, but its secret is a development constant. A signer inside the
PolarFire SoC fabric derives its key from the measured image as well and passed the live gate on 21 December 2026, on
one board, with repeat runs ([the signer](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r03-polarfire-signer/)).
The Linux gateway program of the PolarFire SoC, from the earlier project, still signs with a software key.

**The claim is the combination.** No single piece is new, and the pages say so by name: the timing method follows
*Phantom Timing Leaks on Cortex-M4* (ePrint 2026/2744), the signing and encoding libraries and the attack-matrix idea
are published by others, and the token format and the prover are from the earlier
[Aegis project](/projects/fpga-soc/microchip-polarfire-soc/aegis/). See
[what is new and what is not](/projects/software-security/post-quantum-readiness/attestgate/claim-and-prior-art/c01-what-is-new-and-what-is-not/).

## Labels

Every claim carries one label: **L** live on hardware, **V** vectors or an offline check on the host,
**S** simulation, **D** design intent, **P** pending. The [architecture explorer](/attestgate/explorer/) shows the
same labels on every component and connection.

## Status on 21 December 2026

| Part | State | Label |
|---|---|---|
| STM32H573 board, live COSE evidence | 12 of 12 tokens accepted, 18 of 18 attacks rejected, 4 only by our claims logic | L |
| RW612, live quote and verifier checks | 17 of 17 as expected. Older quote format only | L |
| Zynq UltraScale+, live quote and verifier checks | 20 of 20 as expected. 6 of 6 boot measurements match the boot image. Older quote format only | L |
| Fabric root on the Nexys 4, variants A and C | Live gate passes. Variant A binds the key to the image | L |
| Fabric root, variant A: live COSE evidence | 10 of 10 tokens accepted, 18 of 18 attacks rejected, 4 only by our claims logic. Tokens made again without the FPGA device identifier | L |
| COSE evidence from the RW612 and the Zynq UltraScale+ | Not produced | P |
| Gate 1, attack matrix | 45 of 45 as expected, none of its 39 attacks accepted. Run of 20 December. The same gate code accepted attacks outside the matrix and was corrected on 24 December 2026, see [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction) | V |
| Gate 2, timing on the soft core | Valid gate, stock build passes | L |
| Timing check on the STM32H573 core, from SRAM with TF-M halted | Valid gate, stock build passes, planted branch flagged | L |
| CI gates and evidence bundle | 5 of 5 gates pass from stored evidence of five boards, 55 of 55 self tests. Run of 21 December, with the gate code from before the correction | V |
| Review and tests for the go-cose ML-DSA pull request | Review comment posted, branch re-tested. The conformance vectors (238) and error-path tests (239) were taken into pull request 235, which is open and not merged (29 December) | V |
| Appraisal by Veraison services | Not used | P |
| Timing test inside the STM32 secure partition, option B (first try) | Planted branch flagged, but four of five stock test runs flagged too, and the other stock run and the A/A runs underpowered. Gate invalid. History, the reason for option B2 | L, invalid gate |
| In-partition timing check on the STM32H573, option B2 | Valid gate, stock build passes, planted 24-cycle branch detected. Instruction cache invalidated before each measured window, one board, no power or EM | L |
| PolarFire full design build with Libero SoC 2026.1 | 55.97 % of the 4LUT, timing met. Host build, no board | V |
| PolarFire signer in the fabric, live COSE evidence | 10 of 10 tokens accepted, 18 of 18 attacks rejected. Key derived from the measured image. One board, one run. Not a side-channel or timing evaluation | L |
| PolarFire signer in the fabric, before the board run | Boot ROM simulated on its RTL, prover under emulation. Builds next to the security platform at 68.00 % of the 4LUT with timing met | S, V |
