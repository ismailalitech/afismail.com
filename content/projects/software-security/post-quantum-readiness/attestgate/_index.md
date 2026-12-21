+++
title = "AttestGate: post-quantum attestation on two hardware roots, with two gates"
description = "Evidence signed with ML-DSA-65 by an NXP RW612 board and by a RISC-V soft core in an FPGA, checked by a stock signature library plus our own claims logic, and gated by a 45-case attack matrix and a pre-registered timing test. The claim is the combination, not any single piece."
date = '2026-12-21T00:00:00+01:00'
draft = true
weight = 30

[params]
  project = true
  status = "In progress"
  platform = "NXP RW612 and Digilent Nexys 4 (Artix-7), checked on a Linux PC"
  problem = "Post-quantum attestation papers show a token format or a benchmark. A release gate needs more: a verifier that does not share code with the prover, a list of attacks it must reject, and a timing test that can fail."
  role = "Everything: the soft root of trust, the firmware port, the verifier harness, both gates, the figures and these pages."
  result = "Two roots of trust run live: the RW612 and a NEORV32 soft core in the Nexys 4 fabric, whose measured-boot variant derives its key from the image. A live quote from the RW612 passes 17 of 17 offline checks. The fabric root also emits COSE_Sign1 evidence: 10 of 10 live tokens are accepted by the stock go-cose signature check plus our claims check, and 18 of 18 attacks are rejected, 4 of them only by our claims logic. The attack matrix decides all 45 cases as expected, with no accepted attack; 18 of them need our claims logic, which the stock library does not have. The timing gate found the secret-dependent part of ML-DSA-65 signing cycle-exact in 2800 signatures, flagged a planted leak 2 of 2 times and passed all four A/A controls. Limits: the fabric key is a development constant, the RW612 still answers only the legacy format, the claims are checked by our own logic and by no independent party, the timing result is for one in-order core, and nothing has been appraised by Veraison."
  hardware = "NXP FRDM-RW612, Digilent Nexys 4 (XC7A100T)"
  tools = "go-cose ML-DSA branch with Go 1.27, mldsa-native v2.0.0, NEORV32 v1.13.9, GHDL, openFPGALoader, Python with cryptography (OpenSSL ML-DSA) and cbor2, Vivado on a separate Windows machine"
  action = "/resources/attestgate-explorer/"
  action_text = "Explore the architecture"
  parts_note = "Each part states its evidence level: live on hardware, vectors or offline, simulation, design intent, or pending."
  toc = true
+++

## Overview

AttestGate is a chain of parts that together answer one question: when a device sends signed post-quantum evidence,
how sure can a verifier be, and how do we know the checks themselves work? The parts are two roots of trust that sign
with ML-DSA-65, a verifier made of a stock COSE library and our own claims logic, a matrix of 45 attacks, and a timing
test of the signing code that is pre-registered and has a planted leak to prove that it can fail.

**The claim is the combination.** No single piece is new, and the pages say so by name: the timing method follows
*Phantom Timing Leaks on Cortex-M4* (ePrint 2026/2744), the signing and encoding libraries and the attack-matrix idea
are published by others, and the token format and the verifier are from the earlier
[Aegis project](/projects/fpga-soc/microchip-polarfire-soc/aegis/). See
[what is new and what is not](/projects/software-security/post-quantum-readiness/attestgate/claim-and-prior-art/c01-what-is-new-and-what-is-not/).

## Labels

Every claim carries one label: **L** live on hardware, **V** vectors or an offline check on the host,
**S** simulation, **D** design intent, **P** pending. The [architecture explorer](/attestgate/explorer/) shows the
same labels on every component and connection.

## Status on 21 December 2026

| Part | State | Label |
|---|---|---|
| RW612 prover, live quote and verifier checks | 17 of 17 as expected | L |
| FPGA soft root of trust, variants A and C | Live gate passes; variant A binds the key to the image | L |
| Fabric root, variant A: measured boot | Boot ROM measures the image, key derived and locked; one changed byte gives another measurement and key | L |
| Fabric root, variant A: live COSE evidence | 10 of 10 tokens accepted, 18 of 18 attacks rejected; 4 only by our claims logic | L |
| RW612 COSE evidence | Not produced; legacy format only | P |
| Gate 1, attack matrix | 45 of 45 as expected, no accepted attack | V |
| Gate 2, timing | Valid gate, stock build passes | L |
| Appraisal by Veraison services | Not used | P |
| PolarFire signer in the fabric, STM32 prover | Not built | D |
| Gates in CI | Not wired | P |
