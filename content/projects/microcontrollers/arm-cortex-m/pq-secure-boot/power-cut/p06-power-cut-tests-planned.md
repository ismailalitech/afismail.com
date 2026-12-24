+++
title = "Power-cut tests"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "The design of the power-cut campaign during an image swap, the proof that the USB-port cut powers the board off, the outcome classes and the limits. The main campaign of 81 cuts on the non-secure image is in."
weight = 60

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

**Status: the main campaign on the non-secure image (permanent-swap mode) is finished: 81 cuts. The numbers are small, and the threats to validity are listed under the table.** The design section is the plan; its time and wear figures are estimates unless a line says measured.

## What the test is for

The update path swaps images with a revert. A power cut in the middle of a swap must leave the board in a state that boots a signed image or recovers on the next reset, and it must never boot an image that failed verification.

## Design

- **Update under test.** The main campaign uses the non-secure image: a small image (hybrid-signed, 65,222 B, 8 flash sectors, 2 swap operations) with a swap of about 1 s. A small second campaign on the secure image covers only the path that uses the scratch area, because the swap trailer shares the last sector there. The "new" image is the same payload with the header version bumped (counter unchanged) and re-signed with the test keys, so every swap is of a validly signed image.
- **Ping-pong swaps, no re-staging.** Staging an image takes 10 to 30 s under reset, so it is done once. A permanent swap leaves the old image in the secondary slot, so the next cut is armed by writing one trailer sector (about 3 to 4 s) and the images swap back and forth. A second mode requests a test swap and resets, to cut during the revert.
- **Marker BL2.** A build with phase markers (see [Build and tooling](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/build/p03-build-and-tooling/)) prints a short marker at the three states of each swap operation, at the validation of the secondary image, at finalisation and before the jump, plus one state line. Each cut is binned by the last marker seen and the next boot's own status report, not by where the cut was aimed. The markers cost about 1 ms of UART time each, and a test-only 3 s delay at BL2 start lets the console come up after power-on. Both are disclosed as changes to the timing.
- **Cutting power.** The ST-LINK of the board sits on a USB hub with per-port power switching, and the port is switched off and on from the PC. This removes board and debug power together. The power stays off for at least 1.5 s. Only the board port is cut, matched by its USB ID on every run, and only during a planned test.
- **Calibration.** 20 uninterrupted swaps give the swap duration and the PC-side latency of the port switch. The delay after the marker is then drawn from a distribution: 70 % uniform over the phase window (anchored on its marker, minus the median switch latency) and 30 % within the jitter around state boundaries.
- **Evidence per cut.** The filtered console lines of the first boot (never the raw console, which prints the board address) plus a read of both image regions, both trailer sectors and the scratch area under reset. A full-flash comparison is made every 50 cuts. The estimated time is about 25 s per cut on the non-secure image and about 40 s on the secure one.

### Proof that the cut powers the board off

Measured on the board with the marker build: switching the ST-LINK port off for 3 s made the ST-LINK disappear from the USB device list, and switching it on made BL2 run again from power-on. The console of that run starts at "PSA Crypto init done" and ends at "AEGIS-PROVER 0.6.0 ready"; the first lines are lost because the serial console enumerates 1 to 2 s after power-on, as predicted. So the cut removes power, and nothing else was found to back-power the board. This shows the method works; it is not a cut result.

## Outcome classes

Both sources (console and flash read) are used for every cut.

| Class | Meaning |
|---|---|
| A | old image boots; the update had not started (flag it if the secondary slot was erased) |
| B | the update resumed and completed |
| C | the update was reverted |
| D | new image unconfirmed; reverts on the next reset |
| N | the flash-emulated NV counter sectors differ from each other or have a changed byte outside the two counter words (torn) |
| R | one of the two NV counter words is below its floor (rollback); the run flags it for a human |
| E | counter and image mismatch: **not exercised**, because it would need a security-counter bump that makes the old image unbootable |
| F | no valid image: no jump or ready line within 15 s |
| G | the running image's hash is not in the signed set, or the other image changed: it should have been rejected, a security failure |

## Results (main campaign, 81 cuts)

Table and chart come from `tools/pqboot-cuts/make_cuts_table.py` run on a copy of the campaign log (`cuts.jsonl`). Cuts are binned by the last marker seen, not by where the cut was aimed, with 9 cuts per phase. The `recovery` landing columns come from a classifier that was wrong for the first 66 cuts; it was fixed, so the landing counts are only reliable for the cuts after the fix. Class B is hash-based and is not affected by that bug. The "none" landing is the cut that has no record of the next boot (class X).

| Phase | n | class B | class R | class X | landing: after_swap | landing: mid_swap_resumed | landing: none | F+G | 95 % upper bound on F+G rate | N+R |
|---|---|---|---|---|---|---|---|---|---|---|
| val_sec | 9 | 9 | 0 | 0 | 1 | 8 | 0 | 0 | 33 % | 0 |
| swap_begin | 9 | 9 | 0 | 0 | 1 | 8 | 0 | 0 | 33 % | 0 |
| op_0_s0 | 9 | 9 | 0 | 0 | 1 | 8 | 0 | 0 | 33 % | 0 |
| op_0_s1 | 9 | 9 | 0 | 0 | 1 | 8 | 0 | 0 | 33 % | 0 |
| op_0_s2 | 9 | 8 | 1 | 0 | 1 | 8 | 0 | 0 | 33 % | 1 |
| op_1_s0 | 9 | 9 | 0 | 0 | 2 | 7 | 0 | 0 | 33 % | 0 |
| op_1_s1 | 9 | 8 | 0 | 1 | 2 | 6 | 1 | 0 | 33 % | 0 |
| op_1_s2 | 9 | 9 | 0 | 0 | 3 | 6 | 0 | 0 | 33 % | 0 |
| finalize | 9 | 9 | 0 | 0 | 3 | 6 | 0 | 0 | 33 % | 0 |
| all | 81 | 79 | 1 | 1 | 15 | 65 | 1 | 0 | 4 % | 1 |

![Cuts per phase by outcome class: 79 class B, 1 class R and 1 class X in 81 cuts.](/images/pqboot/cut-results.svg)

How to read it:

- **Class B in 79 of 81 cuts**: the update resumed and completed.
- **0 class F, 0 class G and 0 class N in 81 cuts.** With 0 failures in n cuts the one-sided 95 % upper bound on the failure rate is about 3/n: about 4 % for all 81 cuts, and 33 % for a single phase of 9. A bound of 33 % is not a safety claim.
- **One class R cut** (phase op_0_s2, cut 5): the run flagged an NV counter word below its floor and stopped. Afterwards both twin sectors read equal and still rising (no lasting rollback). The most likely cause is a bug in the test tool (it judged a later full-flash read before an earlier post-cut read), so this is inferred, not proven: the raw reads were not stored. The tool was fixed. The cut stays in the table as R and is not counted as a pass.
- **One class X cut** (phase op_1_s1, cut 6): the owner stopped the run on this cut (exception "Terminated"), so there is no result for it. It is counted as neither pass nor failure.

### Threats to validity

- **Instrumented BL2.** The bootloader under test prints UART markers (about 1 ms each) and has a test-only 3 s delay at start. Timing is not that of the product build.
- **Hub cut, not rail-measured.** Power is switched at a USB hub port from the PC. The PC-side latency is measured; the real rail decay at the board is not. The cut method is `hub_power` (true power loss of board and debug probe), but where inside a flash operation it lands is statistical.
- **Test keys only**, product state Open, dummy provisioning.
- **Small n per phase** (9), so only large failure rates could have shown up.
- **Class E (counter bump) is not exercised**: it needs a security-counter increase that makes the old image unbootable.
- **The revert and secure-image (scratch) paths have not been run yet.** Only permanent swaps on the non-secure image are in this campaign.
- **A probe reset is not power loss.** Results from `probe_reset` cuts, where used, test reset-time recovery only and are not mixed into this table.
- **Hybrid verify time is dominated by ECDSA P-256, not by ML-DSA.** The stock software ECDSA P-256 check (p256-m) costs about 70.9 million cycles (284 ms) per verify and ML-DSA-65 about 3.94 million (15.8 ms), so the hybrid build is slightly slower than the baseline. Nothing here shows that post-quantum verification is faster; see [the results page](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p04-results-on-the-board/).

## Flash wear and the cap

Flash wear is the one thing in this campaign that is **not reversible**. Each cut on the non-secure image erases the scratch area about 3.5 times, and a cut on the secure image about 8.5 times. The safe default is a cap of **3,000 scratch erases** (about 600 non-secure cuts plus 60 secure cuts plus 60 revert cuts), counted per sector in a ledger. A full 300 cuts per phase needs an explicit go from the owner, and the endurance figure of the flash is to be checked in the datasheet first.

## Abort conditions

The campaign stops at the first F or G (after dumping the evidence), on any "Unexpected value" or "panic" line, when the option bytes differ from the expected values, when anything changes in the BL2 area or in the other image, when the ST-LINK does not come back within 10 s three times, after two tool errors, when more than 5 % of markers are missing, or when the wear cap is reached. Power is never cut while the option bytes differ or while a flash tool is running, because BL2 reprograms option bytes at boot if they differ from the expected ones. Cuts after the jump line are avoided.

## Recovery and safety

An F is not a brick in the Open product state, because access under reset stays available. Only test-signed images are used and the write protection stays on. If a cut leaves the board without a valid image, the recovery rewrites only the sectors that differ from the known-good dump outside the BL2 area, with verify, and expects the firmware ready line. A final restore checklist returns the board to its pre-session image.

## Statistical limits

- The cut time has jitter of tens of milliseconds from the PC side, so a flash erase of 1.3 to 2.9 ms cannot be aimed at. Short status writes cannot be aimed either; hits there are reported as chance.
- The results will be stated in the form "N cuts, 0 observed F or G, Wilson 95 % upper bound x", never as "power-fail safe".
- The planned size is up to 300 cuts per phase (design), limited by the wear cap above unless the owner agrees otherwise.

## What exists besides the cuts

The harness was first tested against a software simulator of a swap-with-scratch bootloader (host test): 500 cuts with the correct model gave 0 F and 0 G; a deliberately buggy model that boots an unverified mixed slot produced class G in 139 of 500 cuts. This shows that the harness logic can detect the failure it is meant to detect. It says nothing about the real bootloader; the table above is the only real-board evidence.
