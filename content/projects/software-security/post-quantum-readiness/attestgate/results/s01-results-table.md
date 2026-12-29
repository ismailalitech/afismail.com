+++
title = "Results table"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "All results of AttestGate with the evidence level of each: S simulation, L live on hardware, V vectors or offline, D design intent, P pending."
weight = 10
+++

State of 21 December 2026, with the rows on gate 1, the CI gates and the validation of the claims corrected on 24 December 2026
(see [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction)).
On 29 December 2026 the rows on STM32 option B, the PolarFire pipe speed, boot log and gateway, and the go-cose pull requests were corrected,
and a row on the hosted CI run was added (see [the list](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#corrections-of-29-december-2026)). Labels: **S** simulation, **L** live on hardware, **V** vectors or offline check,
**D** design intent, **P** pending.

| Result | Number | Label |
|---|---|---|
| STM32H573 live COSE evidence (stock go-cose, stock ES256 on the nested token, our claims check) | 12 of 12 tokens accepted, 2 of 2 after a reset. 0.84 to 1.13 s per token | L |
| STM32H573 live COSE attacks | 18 of 18 rejected: 14 by the stock library alone, 4 only by our claims logic | L |
| STM32H573 nested-token attacks under a key treated as enrolled | 2 of 2 rejected, only by our nested checks. The nested key is TF-M's public development key, so anyone can forge the nested token. This shows our parsing, not a protection | L |
| STM32H573 measurements against the image files | 2 of 2 match, also after a reset | L |
| STM32H573 key | stable across requests and a reset. Same as recorded before a full flash erase | L |
| Zynq UltraScale+ live quote verified by OpenSSL ML-DSA-65 | all quotes. Stable key. Hedged signatures differ | L |
| Zynq UltraScale+ verifier checks on live quotes | 20 of 20 as expected | V |
| Zynq UltraScale+ boot measurements against the boot image | 6 of 6 match | L |
| RW612 live quote verified by an independent ML-DSA-65 implementation | all fresh quotes. Stable key | L |
| Verifier logic on the real RW612 tokens | 17 of 17 as expected | V |
| RW612 reference value versus release hash | differ in the first 1024 bytes only (0x00 against 0xFF) | L |
| Soft core, variant C: live gate | pass. 4 tokens in 6 requests. Hedged signatures differ | L |
| Soft core, variant A: live gate with the ROM measurement | pass. One-byte image change gives another key | L |
| Soft core, variant A boot ROM in simulation | 26 of 26 checks | S |
| Soft core, variant A measured boot on the board | ROM measures the image, CDI derived and locked. One changed byte gives another measurement and key | L |
| Soft core, variant A live COSE evidence (stock go-cose plus our claims check), tokens made again without the FPGA device identifier | 10 of 10 tokens accepted. Sign 1.4 to 17.6 s at 50 MHz | L |
| Soft core, variant A key with the new image | same key on a reload, another key for a one-byte change | L |
| Soft core live COSE attacks | 18 of 18 rejected: 14 by the stock library alone, 4 only by our claims logic | L |
| Soft core, ML-DSA-65 on the board (variant C, 100 MHz) | key generation 0.25 s. Signature average of 5: 0.84 s (0.33 to 2.0 s). The 1,593 signatures of gate 2 give a mean of about 1.5 s. Verification 0.24 s | L |
| Prover on the PC and under RISC-V emulation | 18 of 18 cases each, same key on both | V |
| Gate 1 attack matrix, run of 20 December | 45 of 45 as expected. None of the 39 attacks in the matrix accepted | V |
| Of those, rejected only by our claims logic | 18 (valid signature, bad claims) | V |
| Gate 1 expiry of the attestation result | 6 of 6 | V |
| Gate 1 code of 20 December on three new attack sets (review inside the project, 24 December 2026) | accepted 80 of 207, 163 of 298 and 186 of 341 attacks, and rejected the 10 stored genuine tokens of the fabric root. The sets were written to find gaps, so this is not a rate | V |
| Corrected gate 1 code of 24 December 2026 on the same sets | 0 of 207, 0 of 298 and 0 of 341 attacks accepted. 45 of 45 matrix cases as expected. 35 of 35 stored genuine live tokens accepted. 29 of 31 genuine cases of the first set accepted, the other 2 rejected by choice (a reference without a version). Checked inside the project only | V |
| Gate 2 timing, stock build | secret part cycle-exact in 2800 of 2800 signatures | L |
| Gate 2 planted leak | flagged 2 of 2 (max t 14.1 and 14.6) | L |
| Gate 2 A/A controls | 4 of 4 pass (stock t = 0, leak build 2.0 and 0.6) | L |
| Gate 2 attempt count | mean 5.10 (FIPS 204: 5.1). Geometric fit p = 0.11 | L |
| STM32H573 core-level timing check (13 runs of 1000 signatures, SRAM, TF-M halted) | gate valid, stock pass. Stock max abs t 1.34 | L |
| STM32H573 planted branch | flagged 2 of 2 (t 22.2 and 24.0), in both halves | L |
| STM32H573 A/A controls | 2 of 2 pass on the stock build. 2 on the branch build underpowered, not flagged | L |
| STM32H573 planted table lookup (information only) | not detected (max abs t 2.57). No difference expected from SRAM, which the instruction cache (on during the runs) does not cover | L |
| CI gates from stored evidence | 5 of 5 pass: integrity, acceptance, attacks, timing, leak. Stored tokens from five boards, the PolarFire ones 10 of 10 (one board, repeat runs) | V |
| CI attack cases | 155 rejected, 16 controls accepted. 117 fall in nine named classes, 38 in none. 141 of 155 accepted by a deliberately weakened verifier | V |
| CI self tests | 55 of 55 (a deleted input or a planted bug turns the right gate red) | V |
| CI gates in a hosted run (GitHub Actions, private repository), latest on 28 December 2026 | 5 of 5 pass, 61 of 61 self tests. The timing gate there also recomputes the STM32 option B2 result. Gate 1 code from before the correction | V |
| CI gates with the corrected gate 1 code | no figures published. The three rows above are from 21 December, with the gate 1 code from before the correction | P |
| PolarFire full design, Libero SoC 2026.1 on the PC, before the board run | 52,345 of 93,516 4LUT (55.97 %), timing met in all corners, 54 min | V |
| PolarFire security platform alone | 26,702 4LUT (28.55 %), timing met. The two bus clocks were treated as unrelated, so it is optimistic on the one crossing between them | V |
| PolarFire signer boot ROM in GHDL on the real RTL, through the APB pipe | 26 of 26 checks | S |
| PolarFire signer prover code under QEMU (RV32) and x86, COSE gate. Host emulation, not the signer RTL | same key and token on both. 4 of 4 tokens, 18 of 18 attacks rejected | V |
| PolarFire signer Linux bridge over a register model. Host emulation, not the signer RTL | 4 of 4 tokens, 18 of 18 attacks rejected | V |
| PolarFire signer alone, Libero build | 11,108 4LUT (11.88 %), 102 LSRAM, timing met at 50 MHz | V |
| PolarFire signer next to the security platform, Libero build | 63,590 of 93,516 4LUT (68.00 %), 131 of 308 LSRAM, timing met in all corners. Hold +0.001 ns at 125 MHz, thin | V |
| PolarFire netlist boundary check | no net of the signer's CPU, memories, boot ROM or secret register block leaves the block | V |
| PolarFire signer on the board: programming | fabric only, MPFS095T Discovery Kit, Libero SoC 2026.1 and FlashPro5. Fabric and sNVM init clients only, no eNVM, no security data, no fuses or lock bits. eNVM digest unchanged (55b85278...). Verify passed. Design version 88, checksum ADEB, fabric digest 55fdc386... | L |
| PolarFire signer on the board: measured boot | ROM measured the 63,828 byte signer image. Measurement edf44e88... equals the SHA-256 of the 63,812 byte prover image. Key derived from it (CDI) and locked, `# ready`. Key fingerprint 234e5bb1... Init (key generation) 24.5 million cycles at 50 MHz | L |
| PolarFire signer on the board: live COSE evidence (stock go-cose at b0d74ef plus our claims check), 13 requests | 10 of 10 genuine tokens of 3,612 bytes accepted. About 1 to 8 s per token over a 115200 baud APB pipe (1.3 to 7.9 s observed). Repeat after a warm reboot: same measurement and key, 5 of 5 tokens accepted, 18 attacks rejected. From the modified boot image with a persistent register page: same measurement and key, 3 of 3 tokens accepted, 18 attacks rejected. One board | L |
| PolarFire signer on the board: live attacks | 18 of 18 attack cases rejected | L |
| PolarFire signer on the board: one-byte image change | other measurement (89e3960a...) and other key (331cbd4f...). Genuine tokens against the original reference rejected | L |
| PolarFire signing time | about 3 s per signature at 50 MHz was the estimate from the Nexys 4 cycle counts. On the board 1 to 8 s per token through the 115200 baud pipe, of which about 0.6 s is transfer by calculation. No performance claim | L, D |
| Veraison services appraisal | not done | P |
| COSE evidence from the RW612 and the Zynq UltraScale+ | not done. They answer the older line protocol only | P |
| Independent validation of the claims | none. Our own logic only. A review inside the project on 24 December 2026 found the gate 1 logic incomplete, see [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction) | P |
| Review and tests for go-cose pull request 235 | posted as a public comment. Re-tested on the updated branch at 7923d55: the generic signer path works. The full test suite of the library passed on the head of 22 December, eedb3de. The live and gate results were not repeated on it and stay tied to b0d74ef. Open on 29 December, not merged | V |
| Conformance vectors for go-cose | sent as pull request 238: 3 verify-only and 3 negative vectors. Taken into pull request 235, and 238 was closed on 21 December | V |
| Error-path tests for go-cose | sent as pull request 239. Taken into pull request 235, and 239 was closed on 21 December | V |
| PolarFire signer, further checks | no side-channel or timing evaluation. The BYPASS reset step was not run. The register page is persistent only through an edited, unsigned vendor boot image, and the cause of its CCACHE DataError and DataFail boot log lines is not known. The unmodified image shows such lines too. The gateway program of the earlier project still signs with a software key. Only a separate test script has used the fabric signer for a gateway quote | not claimed |
| STM32H573 timing test inside the secure partition, option B, first try (timing image of the deployed TF-M secure image, stock 14,000 records, one leaky branch image 8,000 records) | planted branch flagged 2 of 2. Four of five stock test runs flagged as well, put down in a later analysis to instruction-cache state left by the harness. The hedged stock run and the four A/A runs underpowered, minimum detectable difference 27 to 62 cycles. Gate invalid, history, the reason for option B2. The live COSE gate for the STM32 root passed 10 of 10 afterwards (secure slot restored byte for byte) | L |
| STM32H573 in-partition timing check, option B2 (pre-registered, instruction cache invalidated before each measured window, stock 13,944 analysed records, two planted-branch runs) | gate valid, stock pass. `pre_s` 36,665 and `fin_s` 2,939,272 cycles in every record, standard deviation 0. Planted branch of 24 cycles detected in two runs (abs t 31.0 and 30.8, `fin_s` only), A/A runs pass. Cache-state effects from earlier code are excluded by design. One board, one build, fixed seeds, no power or EM measurement. The live COSE gate passed 10 of 10 afterwards (secure slot restored byte for byte) | L |
| Variant B live run | none | P |
| Timing test on the RW612 or any other Cortex-M besides the STM32H573 core | none | P |
| Protected key on the FPGA | not provided. The secret is a development constant | not claimed |

Figures: [attack matrix](/attestgate/attack-matrix.svg), [live COSE attack split](/attestgate/live-cose-split.svg), [timing t-values](/attestgate/timing-t.svg) and
[cycles against attempts](/attestgate/cycles-retries.svg), drawn by `docs/make_figures.py` from the gate result files
and the raw timing lines.
