+++
title = "What is new and what is not"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The claim of AttestGate is a combination. Each single piece has prior art, named here, including the author's own earlier project."
weight = 10
+++

The prior-art check was done on 20 December 2026 by reading the abstracts, the papers or the repository READMEs, not
search snippets.

## The claim

AttestGate combines: live ML-DSA evidence from five boards with different roots of trust (COSE evidence from three of
them), a verifier that uses a library the author did
not write for the signature check, a fixed list of attacks that the verifier must reject, and a pre-registered,
on-board timing test of the signing code with a planted leak and A/A controls, run on a soft core and on a Cortex-M33,
and gates that re-run the acceptance, attack and soft-core timing results from stored evidence and are shown to fail. The combination, measured on the
author's boards, is what this project offers. No single element is new.

## What is not new

| Element | Prior art |
|---|---|
| Pre-registered dudect-style timing test with a positive control and an A/A test | *Phantom Timing Leaks on Cortex-M4: A Pre-registered Evaluation of ML-KEM Decapsulation*, ePrint 2026/2744, and dudect (Reparaz, Balasch, Verbauwhede, 2017). It covers ML-KEM on a bare Cortex-M4. This project applies the method to ML-DSA signing on an FPGA soft core. It also shows that a harness can add a few-cycle phantom leak, which this project met (see the [timing gate](/projects/software-security/post-quantum-readiness/attestgate/gates/g02-timing-gate/)). |
| ML-DSA signing time varies by design | The rejection loop is part of the algorithm. A report on an RP2040 (arXiv 2603.19340) recovers the attempt count from wall-clock time. This project's data agrees. |
| Attack matrices for post-quantum attestation | Two recent papers on PLC attestation (arXiv 2612.06716) and checkpointed attestation (arXiv 2611.07476) test replay, rollback, downgrade and malformed input. |
| ML-DSA in COSE and EAT | RFC 9964 defines ML-DSA for COSE. WolfCOSE (wolfSSL) implements ML-DSA COSE with EAT and PSA token handling in C. |
| ML-DSA in a root of trust | Caliptra 2.x signs its DICE certificates with ML-DSA-87 in silicon. Its ML-DSA hardware has a published power-analysis attack (ePrint 2025/009). |
| ML-DSA in the Veraison toolchain | The go-cose pull request 235 adds it and is not merged (state of 29 December 2026). Veraison cannot verify ML-DSA until it merges. This project uses the branch, posted a review with tests on it and sent its vectors (238) and tests of the error paths (239) as separate pull requests, which were closed after 235 took them in. It does not claim authorship of pull request 235. |
| The token format and the prover | The earlier [Aegis project](/projects/fpga-soc/microchip-polarfire-soc/aegis/) published ML-DSA-65 evidence as EAT in COSE_Sign1, the Prover SDK, a verifier and a red-team harness. The same SDK core runs here. Its own checker is the author's code, so it is a cross-check and not an independent verifier. |

## What this project does not claim

- The first post-quantum attestation on a microcontroller or an FPGA, the first attack matrix, or a new timing method.
- That Veraison appraises the evidence, or that the verifier is independent in every sense. The signature library is
  stock. The claims logic that decides 18 of the 45 cases is ours. A review inside this project on 24 December 2026 found
  that logic incomplete in gate 1, see [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).
- That the claims logic is complete, or that the attack lists measure coverage. They are fixed lists.
- That ML-DSA signing is constant-time. It is not, by design. The test is of the secret-dependent part.
- Side-channel security. A timing gate says nothing about power or electromagnetic leakage.
- A protected key on the FPGA. See [the fabric root of trust](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/).
