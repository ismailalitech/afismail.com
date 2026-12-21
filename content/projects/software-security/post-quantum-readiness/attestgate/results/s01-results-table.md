+++
title = "Results table"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "All results of AttestGate with the evidence level of each: S simulation, L live on hardware, V vectors or offline, D design intent, P pending."
weight = 10
+++

State of 21 December 2026. Labels: **S** simulation, **L** live on hardware, **V** vectors or offline check,
**D** design intent, **P** pending.

| Result | Number | Label |
|---|---|---|
| RW612 live quote verified by an independent ML-DSA-65 implementation | all fresh quotes; stable key | L |
| Verifier logic on the real RW612 tokens | 17 of 17 as expected | V |
| RW612 reference value versus release hash | differ in the first 1024 bytes only (0x00 against 0xFF) | L |
| Soft core, variant C: live gate | pass; 4 tokens in 6 requests; hedged signatures differ | L |
| Soft core, variant A: live gate with the ROM measurement | pass; one-byte image change gives another key | L |
| Soft core, variant A boot ROM in simulation | 26 of 26 checks | S |
| Soft core, variant A measured boot on the board | ROM measures the image, CDI derived and locked; one changed byte gives another measurement and key | L |
| Soft core, variant A live COSE evidence (stock go-cose plus our claims check) | 10 of 10 tokens accepted; sign 1.4 to 11.4 s at 50 MHz | L |
| Live COSE attacks | 18 of 18 rejected: 14 by the stock library alone, 4 only by our claims logic | L |
| Soft core, ML-DSA-65 on the board (variant C, 100 MHz) | key generation 0.25 s; signature average 0.84 s (0.33 to 2.0 s in 5); verification 0.24 s | L |
| Prover on the PC and under RISC-V emulation | 18 of 18 cases each, same key on both | V |
| Gate 1 attack matrix | 45 of 45 as expected; 0 accepted attacks | V |
| Of those, rejected only by our claims logic | 18 (valid signature, bad claims) | V |
| Gate 1 expiry of the attestation result | 6 of 6 | V |
| Gate 2 timing, stock build | secret part cycle-exact in 2800 of 2800 signatures | L |
| Gate 2 planted leak | flagged 2 of 2 (max t 14.1 and 14.6) | L |
| Gate 2 A/A controls | 4 of 4 pass (stock: t = 0; leak build: 2.0 and 0.6) | L |
| Gate 2 attempt count | mean 5.10 (FIPS 204: 5.1); geometric fit p = 0.11 | L |
| Veraison services appraisal | not done | P |
| COSE evidence from the RW612 | not done; it answers the older line protocol only | P |
| Independent validation of the claims | none; our own logic only | P |
| Gates in CI (SecureBench) | not wired | P |
| PolarFire signer in the fabric | not built | D |
| STM32 TF-M prover | not built | D |
| Variant B live run | none | P |
| Timing test on the RW612 or any Cortex-M | none | P |
| Protected key on the FPGA | not provided; the secret is a development constant | not claimed |

Figures: [attack matrix](/attestgate/attack-matrix.svg), [live COSE attack split](/attestgate/live-cose-split.svg), [timing t-values](/attestgate/timing-t.svg) and
[cycles against attempts](/attestgate/cycles-retries.svg), drawn by `docs/make_figures.py` from the gate result files
and the raw timing lines.
