+++
title = "Limits and what is not claimed"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The limits of the evidence, in one list, and a correction of 24 December 2026 about the claims logic."
weight = 20
+++

## Correction

Added on 24 December 2026.

**What was wrong.** Pages of this project said that the attack matrix had "no accepted attack", and one page said that
the claims logic checks "everything that a valid signature does not guarantee". The first was true only of the 39
attacks in the matrix. The second was not true. Other pages wrote "our claims logic" as if it were one program, and
called the owner's checker "unmodified" without a date.

**What was found.** On 24 December 2026 a review inside this project took the gate 1 code from before the correction,
the code behind the published 45 of 45 result, and ran it on three new sets of attacks that were written to find gaps.

| Set | Attacks | Accepted by the gate 1 code from before the correction | Accepted by the corrected code |
|---|---|---|---|
| 1 | 207 | 80 | 0 |
| 2 | 298 | 163 | 0 |
| 3 | 341 | 186 | 0 |

- In set 1, 38 of the 80 also passed the owner's checker.
- The code did not check the signature, nonce, lifecycle, profile or signer of a nested platform token. It did not
  compare the platform profile or the form that the reference expects. It accepted unknown claims, a component listed
  twice, extra header fields, a non-empty unprotected header, encodings that are not deterministic and some malformed
  version strings.
- It also rejected genuine evidence: the 10 stored tokens of the fabric root, because their version string has a suffix,
  and 5 of 35 genuine cases of set 3. The live result of the fabric root (10 of 10 accepted) came from the claims check
  of the live script, which is separate code.
- In set 1 every accepted attack needs a token signed with the device's ML-DSA key, apart from variants that change only
  the envelope of a token, such as its unprotected header. For the synthetic packs that key comes from a public test seed.

**What was changed.** The gate 1 code was corrected on 24 December 2026. The corrected code rejects every attack of the
three sets, still decides the 45 cases of the matrix as expected and accepts the 35 stored genuine live tokens of the
STM32H573 and the fabric root. A further search on the same day, with 4400 seeded random bad tokens and 41 hand-made
cases, found no token with a false claim that the corrected gate accepts. The published 45 of 45 numbers are those of
the run of 20 December. They stay on these pages, now with their scope: 39 attacks, a fixed list.

**What these numbers do not show.**

- The three sets were written to find gaps in this code. The counts are not a rate over all attacks, and 0 accepted by
  the corrected code is not a proof that it is complete. The cases of set 3 were written after reading the corrected code.
- The review, the correction and the search were all done inside this project. No outside party has looked at the claims logic.
- The owner's checker, as the gate runs it since 24 December 2026, is a corrected copy that shares its new checks with
  the claims logic. Its agreement on those checks is not a second opinion. The gate still gives it no reference values.

**Not corrected yet.**

- **The CI bundle.** It was moved to the corrected gate 1 code on 24 December 2026. That change is not reviewed yet. The CI
  figures on these pages (5 of 5 gates, 155 attacks rejected, 16 controls accepted, 55 of 55 self tests) are still
  those of 21 December with the older code. They hold for the attacks in that CI list and say nothing about attacks
  outside it.
- **The claims checks of the live scripts.** The live COSE results of the STM32H573 and the fabric root (12 of 12 and
  10 of 10 tokens, 18 of 18 attacks on each) were decided by a separate claims check in each live script, not by the
  gate 1 code. Those checks were not tested with the new sets and were not changed. Reading them showed at least one
  check that is looser than in the corrected gate. The 18 attacks per board are a fixed list as well. The claims check
  behind the PolarFire result was not looked at, and the PolarFire tokens were not run through the corrected gate 1 code.
- **The live runs were not repeated.** They need the boards.
- **Versions.** The corrected gate compares only the number of a version. Text after the number is not compared, and a
  short version such as 1.0 counts as equal to 1.0.0. A reference value without a version is rejected by choice. By that
  rule the corrected code rejects 2 of the 31 genuine cases of set 1.
- **Unusual encodings of a nested platform token.** Some are still accepted when the signature and the values of the
  token are correct. No false claim was found to pass this way.
- **The cross-check tool on the command line.** The same search found defects in command-line modes of the corrected
  copy of the owner's checker. That tool is a cross-check and not part of the gate 1 decision. The details are held
  back until the defects are fixed.
- **The report and the figure of gate 1** are those of the run of 20 December.

Later changes to this list will be added here with their date.

## Limits

- **Not independent in every sense.** The signature check is a stock library on an unmerged branch. The claims logic is
  ours and decides 18 of the 39 attacks in the 45 cases. The owner's checker is the author's own, and since
  24 December 2026 the gate uses a corrected copy of it that shares checks with the claims logic.
- **No appraisal by Veraison.** It cannot verify ML-DSA until the library change lands, and a scheme would be needed.
- **Encodings differ, partly.** The STM32H573 and the fabric root emit COSE evidence that the stock library and our
  claims check accept (12 of 12 and 10 of 10 live tokens, 18 of 18 attacks rejected on each). The RW612 and the Zynq
  UltraScale+ still answer only the older line protocol, so the encoding gap is open for them. Gate 1 attacks COSE
  tokens from synthetic packs.
- **Claims are checked only by our own logic.** For the live COSE tokens 4 of 18 attacks on each board are rejected
  only there. No independent party validates the claims. A review inside this project on 24 December 2026 found the
  gate 1 claims logic incomplete, see the correction above.
- **Anyone can forge the STM32 inner token.** The nested PSA token is signed with TF-M's published development
  attestation key, the same on every board, so anyone can forge it. Its boot seed is a constant. Only the ML-DSA-65
  signature ties the evidence to this chip. The nested checks show that our logic parses and checks the token, not that
  it is authentic. The earlier [Aegis page on the STM32](/projects/fpga-soc/microchip-polarfire-soc/aegis/attesting-an-endpoint/a04-attest-the-stm32/) gives the detail.
- **The Zynq UltraScale+ key binding is not checked.** Its key is stable and its six boot measurements match the boot
  image, but how the key is bound to the chip was not tested in this project. It measures no programmable logic,
  kernel or root file system.
- **The PolarFire fabric signer ran on one board.** The Linux gateway of the earlier project on the same board
  still signs with its own software key. The fabric signer passed the live gate on 21 December 2026: 10 of 10 tokens
  and 18 of 18 attacks as expected. A repeat after a warm reboot (5 of 5 tokens) and a run from a modified boot image (3 of 3 tokens) gave the same measurement and key. The key is derived from the image measurement, so a changed image is a different
  identity by design. Its secret is a constant in the bitstream, with JTAG and the programming file outside the
  boundary. There is no side-channel or timing evaluation of it. The register page is now persistent, but only
  through an edited vendor boot image that is not signed and that disables three overlapping vendor nodes. The boot log of that image shows CCACHE DataError and DataFail lines that have not been compared with the original image, so this is an open point. The BYPASS reset step was not run, because the pipe script has no supported command for it. Signing takes
  seconds because of the 19200 baud pipe, and no performance claim is made.
- **Synthetic vectors.** The re-signing attacks use a public test seed. They test claims logic, not a device.
- **The firmware reports its own measurement.** On the STM32 it is the bootloader's record, not proof of the running
  code.
- **The RW612 measures itself.** No secure boot, so modified firmware could report the good hash. Not tested. The
  reference value in the earlier release did not match the flash image in its first 1 KB.
- **The fabric secret is a development constant.** Variant A is measured boot with key binding. It does not resist
  anyone with the bitstream, a flash dump or JTAG, a modified bitstream, fault injection or side channels.
- **Timing, one core.** In-order, no caches, internal block RAM, one compiler output, one bitstream. Variant C ran at
  100 MHz although its build missed setup timing by 35 ps. A pass is evidence at 2800 signatures, not a proof. The
  classes are coarse and the planted leak is synthetic.
- **No power or electromagnetic test.** A timing gate says nothing about them.
- **One STM32 board of three.** Only one of the three STM32H573 boards on the bench could be used.
- **The STM32 timing results have narrow scope.** The first ran from SRAM with TF-M halted. A second run (option B) put the
  timing campaign inside the deployed secure image. Its planted leaks were detected, but its clean runs were
  underpowered, so that gate was invalid. A third run (option B2, pre-registered) invalidated the instruction cache before each measured window and gave a valid gate with a stock pass. It says nothing about cache-state timing channels across calls, because each window starts from an invalidated cache. It covers the ML-DSA signing secret-dependent windows on one board, one build and fixed seeds. It is not a full side-channel evaluation. In the SRAM run a planted table lookup was not
  detected, as expected from SRAM, which the instruction cache (on during the runs) does not cover, and the A/A runs on the branch build were underpowered.
- **The CI gates read stored evidence.** They re-run the acceptance of the stored live tokens, the attack cases and the
  soft-core timing result. They do not re-run the STM32 timing check, the 17 RW612 and 20 Zynq UltraScale+ offline
  cases (the acceptance gate uses 4 of 4 stored quotes of each), the PolarFire simulation and build or anything live. A GitHub Actions workflow and a Docker build exist and the five gates pass in a clean container with no network, but the workflow has not run on a hosted service. They run by hand
  on one PC in practice, and they do not show that a board is secure today. The evidence bundle is not published.
- **Statements about other people's work** come from abstracts, papers or READMEs read on 20 December 2026 and may
  change.

## Not claimed

- The first post-quantum attestation on a microcontroller or an FPGA, the first attack matrix, a new timing method.
- That ML-DSA signing is constant-time, or that the stock build is side-channel secure.
- A protected or tamper-resistant key, secure boot, or equivalence to a silicon root of trust.
- That a stock verifier appraises the evidence, or authorship of the go-cose pull request.
- That the claims logic is complete, or that the attack lists measure coverage. They are fixed lists.
- Anything beyond one board for the PolarFire fabric signer, or a side-channel or timing result for it.
- A timing result for any other Cortex-M, or a result for the deployed STM32 image that holds across cache states. Option B was invalid, and option B2 starts every measured window from an invalidated instruction cache.
- Any result of the earlier Aegis project as an AttestGate result.
