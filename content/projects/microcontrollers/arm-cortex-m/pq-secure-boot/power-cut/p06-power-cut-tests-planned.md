+++
title = "Power-cut tests"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "The design of the power-cut campaign during an image swap, the proof that the USB-port cut powers the board off, the outcome classes and the limits. 81 cuts on the non-secure image are in; none is confirmed to have interrupted a swap."
weight = 60

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

**Status: the main campaign on the non-secure image (permanent-swap mode) is finished: 81 cuts. No cut is confirmed to have landed inside a swap, so this is not yet evidence about interrupted swaps. The threats to validity are listed under the table.** The design section is the plan; its time and wear figures are estimates unless a line says measured.

## What the test is for

The update path swaps images with a revert. A power cut in the middle of a swap must leave the board in a state that boots a signed image or recovers on the next reset, and it must never boot an image that failed verification.

## Design

- **Update under test.** The main campaign uses the non-secure image: a small image (hybrid-signed, 65,222 B, 8 flash sectors, 2 swap operations) with a swap of about 1 s. A small second campaign on the secure image covers only the path that uses the scratch area, because the swap trailer shares the last sector there. The "new" image is the same payload with the header version bumped (counter unchanged) and re-signed with the test keys, so every swap is of a validly signed image.
- **Ping-pong swaps, no re-staging.** Staging an image takes 10 to 30 s under reset, so it is done once. A permanent swap leaves the old image in the secondary slot, so the next cut is armed by writing one trailer sector (about 3 to 4 s) and the images swap back and forth. A second mode requests a test swap and resets, to cut during the revert.
- **Marker BL2.** A build with phase markers (see [Build and tooling](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/build/p03-build-and-tooling/)) prints a short marker at the three states of each swap operation, at the validation of the secondary image, at finalisation and before the jump, plus one state line. The plan was to bin each cut by the last marker seen and the next boot's own status report; the chart below is binned by the marker the cut was aimed at. The markers cost about 1 to 2 ms of UART time each (calculated), and a test-only 3 s delay at BL2 start lets the console come up after power-on. Both are disclosed as changes to the timing.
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
| B | the new image boots and stays after another reset; the class alone does not say whether the cut interrupted the swap |
| C | the update was reverted |
| D | new image unconfirmed; reverts on the next reset |
| N | the flash-emulated NV counter sectors differ from each other or have a changed byte outside the two counter words (torn) |
| R | one of the two NV counter words is below its floor (rollback); the run flags it for a human |
| E | counter and image mismatch: **not exercised**, because it would need a security-counter bump that makes the old image unbootable |
| F | no valid image: no jump or ready line within 15 s |
| G | the running image's hash is not in the signed set, or the other image changed: it should have been rejected, a security failure |

## Results (main campaign, 81 cuts)

The table below is the output of `cutladder`, a tool that joins the power-loss records listed in its manifest. Internal names of boards, runs and notes, and one note about where logs are kept, were replaced for this site by a script; no number, row or result was changed (check at the end of the table). One row is one method, one firmware build and one run; the main campaign is row L15. The chart after it comes from `tools/pqboot-cuts/make_cuts_table.py`, run on a copy of the campaign log (`cuts.jsonl`), and bins the 81 cuts by the marker they were aimed at, 9 per phase.

**Recovery labels of the main campaign (row L15).** For the first 66 cuts the tool read the state line of the secure image instead of the non-secure one, so their recovery labels are invalid. **Where row L15 says "66 labels (recovery) excluded", read 66 cuts: 65 wrong labels (`mid_swap_resumed`) and 1 stopped cut without a label (class X).** The tool was then fixed, and only the last 15 cuts have a valid label: all 15 are `after_swap`. Class B rests on the image hashes, the trailer and the boot after another reset, and is not affected by that bug.

**Numbers that are not from the table.** The counts per phase, the latency, delay and wear figures, the harness test against a software model and the cycle counts on this page come from other records of the study.

<!-- cutladder d255720 ladder.md, site copy made by tools/pqboot-cuts/site_ladder.py; do not edit by hand -->
<!-- site-ladder begin -->
# Power-loss evidence ladder, records up to 25 Dec 2026

- One row is one method, one firmware build and one run. Rows are never added.
- Methods, from weakest to strongest: simulation:flash-model; simulation:emulator; injected state (board); probe reset; hub cut.
- Each row has its own number of cuts. A percentage belongs to one row only.
- The bound is the exact one-sided 95 % upper limit of the failing share after n cuts with 0 failures. It assumes independent cuts of the kind that was sampled.
- An excluded label is left out and counted as excluded. It is never replaced.

## Runs

| ID | Method | Cut kind | Firmware under test | Board or model | Producer | n (cuts) | Torn-write cuts (not in n) | Results | Excluded | 95 % upper bound | Limits |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L01 | simulation:flash-model | clean | upstream MCUboot, sig-ecdsa, host build, swap-scratch (source commit c06775a76b2fdb2a, named in the record); simulator core tests, swap-scratch | simulated flash devices on a host PC | MCUboot simulator (bootsim) with count_cuts.py, count_cuts.py sha256 6db92c61d0600e8e | 160,512 | 0 | 0 failed, 37 passed (tests) | none | none: all operations of this model | Flash model on a host PC, upstream source; no real chip. Class counts are tests, not cuts. A test that does not apply to a mode returns early and still counts as passed. Torn-write cuts are a separate column and are not part of n. |
| L02 | simulation:flash-model | clean | upstream MCUboot, sig-ecdsa, host build, swap-move (source commit c06775a76b2fdb2a, named in the record); simulator core tests, swap-move | simulated flash devices on a host PC | MCUboot simulator (bootsim) with count_cuts.py, count_cuts.py sha256 6db92c61d0600e8e | 73,088 | 24,544 | 0 failed, 37 passed (tests) | none | none: all operations of this model | Flash model on a host PC, upstream source; no real chip. Class counts are tests, not cuts. A test that does not apply to a mode returns early and still counts as passed. Torn-write cuts are a separate column and are not part of n. |
| L03 | simulation:flash-model | clean | upstream MCUboot, sig-ecdsa, host build, swap-offset (source commit c06775a76b2fdb2a, named in the record); simulator core tests, swap-offset | simulated flash devices on a host PC | MCUboot simulator (bootsim) with count_cuts.py, count_cuts.py sha256 6db92c61d0600e8e | 53,176 | 0 | 0 failed, 37 passed (tests) | none | none: all operations of this model | Flash model on a host PC, upstream source; no real chip. Class counts are tests, not cuts. A test that does not apply to a mode returns early and still counts as passed. Torn-write cuts are a separate column and are not part of n. |
| L04 | simulation:flash-model | clean | upstream MCUboot, sig-ecdsa, host build, overwrite-only (source commit c06775a76b2fdb2a, named in the record); simulator core tests, overwrite-only | simulated flash devices on a host PC | MCUboot simulator (bootsim) with count_cuts.py, count_cuts.py sha256 6db92c61d0600e8e | 17,216 | 0 | 0 failed, 37 passed (tests) | none | none: all operations of this model | Flash model on a host PC, upstream source; no real chip. Class counts are tests, not cuts. A test that does not apply to a mode returns early and still counts as passed. Torn-write cuts are a separate column and are not part of n. |
| L05 | simulation:emulator | clean | PQBOOT hybrid BL2, unmodified (image b27f4d381dc21521, tied by start image and operation trace); non-secure image update 0.0.0 to 0.0.1, frozen sample | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, BrickProof 0.4.0; sweep.py sha256 92eadacd889ec354, ff643460f226feb7 | 40 | - | 40 recovered-to-new; brickproof fails: 0; secure slot changed: 0; run again after a tool error: 0 | none | at most 7.2 % (n = 40, all cuts) | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. The uninterrupted run has 12,396 flash operations. Quoted, not computed: 12,094 of them belong to the swap (a private result note). |
| L06 | simulation:emulator | clean | PQBOOT hybrid BL2, unmodified (image b27f4d381dc21521, tied by start image and operation trace); non-secure image update 0.0.0 to 0.0.1, before a trailer write | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, BrickProof 0.4.0; sweep.py sha256 92eadacd889ec354, ff643460f226feb7 | 6 | - | 6 recovered-to-new; brickproof fails: 0; secure slot changed: 0; run again after a tool error: 0 | none | none: not a random sample | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. |
| L07 | simulation:emulator | torn_injected | PQBOOT hybrid BL2, unmodified (image b27f4d381dc21521, tied by start image and operation trace); non-secure image update 0.0.0 to 0.0.1, torn program | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, BrickProof 0.4.0; sweep.py sha256 92eadacd889ec354, ff643460f226feb7 | 60 | - | 60 recovered-to-new; brickproof fails: 0; secure slot changed: 0; run again after a tool error: 0 | none | none: not a random sample | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. Torn states are written into the flash image; no operation was interrupted inside the emulator. |
| L08 | simulation:emulator | torn_injected | PQBOOT hybrid BL2, unmodified (image b27f4d381dc21521, tied by start image and operation trace); non-secure image update 0.0.0 to 0.0.1, torn erase | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, BrickProof 0.4.0; sweep.py sha256 92eadacd889ec354, ff643460f226feb7 | 12 | - | 12 recovered-to-new; brickproof fails: 0; secure slot changed: 0; run again after a tool error: 0 | none | none: not a random sample | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. Torn states are written into the flash image; no operation was interrupted inside the emulator. |
| L09 | simulation:emulator | torn_injected | PQBOOT hybrid BL2, unmodified (image b27f4d381dc21521, tied by start image and operation trace); non-secure image update 0.0.0 to 0.0.1, torn trailer write | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, BrickProof 0.4.0; sweep.py sha256 92eadacd889ec354, ff643460f226feb7 | 8 | - | 8 recovered-to-new; brickproof fails: 0; secure slot changed: 0; run again after a tool error: 0 | none | none: not a random sample | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. Torn states are written into the flash image; no operation was interrupted inside the emulator. |
| L10 | simulation:emulator | second_cut | PQBOOT hybrid BL2, unmodified (image b27f4d381dc21521, tied by start image and operation trace); non-secure image update 0.0.0 to 0.0.1, during recovery | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, BrickProof 0.4.0; sweep.py sha256 92eadacd889ec354, ff643460f226feb7 | 10 | - | 10 recovered-to-new; brickproof fails: 0; secure slot changed: 0; run again after a tool error: 2 | none | at most 25.9 % (n = 10, all cuts) | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. 2 of these 10 tests stopped with a tool error at least once and were run again; the class of the completed run is counted. They were run again with cut_limit 9 instead of 4; that this adapter was used stands only in a private result note. |
| L11 | simulation:emulator | clean | PQBOOT hybrid BL2 with planted bug A (image 7beb6ed29803d573, tied by operation trace; no record names the hash); non-secure image update 0.0.0 to 0.0.1, frozen sample | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, version not in the record; sweep.py sha256 ff643460f226feb7 | 40 | - | 7 bricked, 24 recovered-to-new, 9 reverted-to-old; brickproof fails: 16; secure slot changed: 0; run again after a tool error: 25 | none | none: failures were seen | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. The uninterrupted run has 12,394 flash operations. Positive control with a planted bug; build tied by content: its trace is the unmodified one without the 2 writes of swap state 1, and each result fits that trace. 11 of the results lie before the first missing write and would fit every build. 25 of these 40 tests stopped with a tool error at least once and were run again; the class of the completed run is counted. |
| L12 | simulation:emulator | clean | PQBOOT hybrid BL2 with planted bug B (image 8b28f1ea7d7fd02f, tied by operation trace; no record names the hash); non-secure image update 0.0.0 to 0.0.1, frozen sample | STM32H563 model (m33mu, patched) | sweep.py on BrickProof and m33mu, version not in the record; sweep.py sha256 ff643460f226feb7 | 40 | - | 10 bricked, 30 recovered-to-new; brickproof fails: 10; secure slot changed: 0; run again after a tool error: 21 | none | none: failures were seen | patched emulator, H563 model, not H573; local changes not published. Images are signed with test keys. The uninterrupted run has 12,394 flash operations. Positive control with a planted bug; build tied by content: its trace is the unmodified one without the 2 writes of swap state 3, and each result fits that trace. 30 of the results lie before the first missing write and would fit every build. 21 of these 40 tests stopped with a tool error at least once and were run again; the class of the completed run is counted. |
| L13 | probe reset | warm reset | plain MCUboot (Zephyr, swap-scratch) with a test app (image 1cfed3d24f0851d8, named in the campaign file); test-app update 1.0.0 to 1.1.0 | spare STM32H573I-DK board | powercut-bench, powercut-bench 0.1.0 | 16 | - | 16 recovered; landing label: 10 before, 6 inside | none | at most 17.1 % (n = 16, all cuts); at most 39.3 % (n = 6, cuts that landed inside the swap) | A probe reset is not power loss: the supply stays on. The landing label is the producer's own, from the boot after the cut. Test app, images signed with test keys. |
| L14 | probe reset | warm reset | plain MCUboot (Zephyr, swap-scratch) with a test app (image 1cfed3d24f0851d8, named in the campaign file); test-app update 1.0.0 to 1.1.0 | spare STM32H573I-DK board | powercut-bench, powercut-bench 0.1.0 | 9 | - | 9 rolled_back; landing label: none | 9 labels (landing) excluded: The landing label came from call timing and said inside or uncertain, but the boot after each cut said Swap type: revert, so the cuts landed after the swap. The cut classes stay. Source: the powercut-bench README, section probe_reset_fast and boot-evidence landing. | at most 28.3 % (n = 9, all cuts) | A probe reset is not power loss: the supply stays on. Where the cuts landed is not known from a valid label. Test app, images signed with test keys. The run stopped before cut id 9. |
| L15 | hub cut | supply off | PQBOOT marker BL2 (hybrid, with phase markers) (image e03e675a373e34e4, from the manifest, not in the record); non-secure image update 0.0.0 to 0.0.1, perm swap | main STM32H573I-DK board | pqboot run_campaign.py, run_campaign.py sha256 86124e98e79cca85 | 81 | - | 79 B, 1 R, 1 X; recovery label: 15 after_swap | 66 labels (recovery) excluded: The classifier read the STATE line of the secure image, not of the image that was swapped, so these recovery labels are invalid. The cut classes stay. Source: private project notes, main campaign entry and correction of 24 Dec 2026. | at most 18.1 % (n = 15, cuts with a valid recovery label); only for the named part of the row | No cut is confirmed to have landed inside a swap. The record names no cut method, board or BL2 hash; the phase markers fit this BL2 and the campaign source switches the hub port. Timing is sampled from a console marker. Images are signed with test keys. Classes of the cuts with a valid label: 15 B. |
| L16 | hub cut | supply off | PQBOOT marker BL2 (hybrid, with phase markers) (image e03e675a373e34e4, from the manifest, not in the record); non-secure image update 0.0.0 to 0.0.1, test swap | main STM32H573I-DK board | pqboot run_campaign.py, run_campaign.py sha256 86124e98e79cca85 | 4 | - | 4 C; recovery label: 4 after_swap | none | at most 52.7 % (n = 4, all cuts) | No cut is confirmed to have landed inside a swap. The record names no cut method, board or BL2 hash; the phase markers fit this BL2 and the campaign source switches the hub port. Timing is sampled from a console marker. Images are signed with test keys. |
| L17 | hub cut | supply off | PQBOOT marker BL2 (hybrid, with phase markers) (image e03e675a373e34e4, from the manifest, not in the record); non-secure image update 0.0.0 to 0.0.1, perm swap | main STM32H573I-DK board | pqboot run_campaign.py, run_campaign.py sha256 86124e98e79cca85 | 18 | - | 18 B; recovery label: none, 18 without a label | none | at most 15.3 % (n = 18, all cuts) | No cut is confirmed to have landed inside a swap. The record names no cut method, board or BL2 hash; the phase markers fit this BL2 and the campaign source switches the hub port. Timing is sampled from a console marker. Images are signed with test keys. This run recorded no recovery label. |

## Not covered

| ID | What | Method it would need | n (cuts) | Reason |
|---|---|---|---|---|
| G1 | no confirmed hub cut inside a swap on the main STM32H573I-DK board | hub cut | 0 (0 confirmed in each of the runs L15, L17, L16) | No valid recovery label shows a cut inside a swap. |
| G2 | injected state on a board | injected state (board) | 0 (0 runs) | Not run: the wear cap of the boards leaves no room. |
| G3 | PQBOOT BL2 under probe reset | probe reset | 0 (0 runs) | Not run. |
| G4 | plain MCUboot under hub cut | hub cut | 0 (0 runs) | Not run. |
| G5 | secure-image update and revert path under the emulator | simulation:emulator | 0 (0 runs) | Not cut: only the non-secure image update was swept. |

## Narrative only

| ID | What | Status | Reason |
|---|---|---|---|
| N1 | MCUboot simulator with sig-mldsa65 | narrative only, UNVERIFIED | The full logs were not kept. Only short count summaries exist, and they name no source commit; the first of these runs began before the commit was made. No count is shown. |
| N2 | MCUboot simulator on Windows | narrative only, UNVERIFIED | The logs are on a second PC; only the message that reports them was available for this table. No count is shown. |

## Which firmware was tested with which method

| Firmware under test | simulation:flash-model | simulation:emulator: clean | simulation:emulator: second_cut | simulation:emulator: torn_injected | injected state (board) | probe reset | hub cut |
|---|---|---|---|---|---|---|---|
| upstream MCUboot, sig-ecdsa, host build, swap-scratch (c06775a76b2fdb2a) | 160,512 (L01) | not run | not run | not run | not run | not run | not run |
| upstream MCUboot, sig-ecdsa, host build, swap-move (c06775a76b2fdb2a) | 73,088 (L02) | not run | not run | not run | not run | not run | not run |
| upstream MCUboot, sig-ecdsa, host build, swap-offset (c06775a76b2fdb2a) | 53,176 (L03) | not run | not run | not run | not run | not run | not run |
| upstream MCUboot, sig-ecdsa, host build, overwrite-only (c06775a76b2fdb2a) | 17,216 (L04) | not run | not run | not run | not run | not run | not run |
| PQBOOT hybrid BL2, unmodified (b27f4d381dc21521) | not run | 40 (L05); 6 (L06) | 10 (L10) | 60 (L07); 12 (L08); 8 (L09) | not run | not run | not run |
| PQBOOT hybrid BL2 with planted bug A (7beb6ed29803d573) | not run | 40 (L11) | not run | not run | not run | not run | not run |
| PQBOOT hybrid BL2 with planted bug B (8b28f1ea7d7fd02f) | not run | 40 (L12) | not run | not run | not run | not run | not run |
| plain MCUboot (Zephyr, swap-scratch) with a test app (1cfed3d24f0851d8) | not run | not run | not run | not run | not run | 16 (L13); 9 (L14) | not run |
| PQBOOT marker BL2 (hybrid, with phase markers) (e03e675a373e34e4) | not run | not run | not run | not run | not run | not run | 81 (L15); 4 (L16); 18 (L17) |

Manifest sha256 (canonical JSON): 794dc7d658634eb153026e09bad5237bf78b470e47b2ee3c2d96a6a4bdd7d9af
<!-- site-ladder end -->

ladder.json sha256: `8dec451caaa130b9a7527f7ee6d891a786642b5333a68a429c1c34305aa0823a`

**Site copy.** The table is the tool's `ladder.md` (sha256 `423219316a88f17afaa8dab4f649c3946890df3f6dc0b986d2ddbf2e07ef8589`) with 8 fixed text replacements. `tools/pqboot-cuts/site_ladder.py` makes it and checks that replacing them back gives that file again, byte for byte. The site copy has sha256 `9e0f0897315b12b011c566f742a01575e1a799186b133c3e17e46a691b0ffefd`. The original file and the list of names are not published.

![Cuts per phase by outcome class: 79 class B, 1 class R and 1 class X in 81 cuts.](/images/pqboot/cut-results.svg)

How to read it:

- **Class B in 79 of 81 cuts**: the new image was in place, booted and stayed after another reset.
- **No confirmed mid-swap cut.** In all 15 cuts with a valid landing the next boot found the swap already finished. For the other 65 completed cuts the landing is unknown. The number of confirmed interruptions of a swap is therefore 0, and this campaign gives no bound for that case.
- **0 class F, 0 class G and 0 class N in the 80 cuts with a result.** The only bound given for this run is the one in row L15: a failure rate of at most 18.1 % (exact one-sided 95 % upper bound, n = 15, the cuts with a valid recovery label). It is for cuts made in this way on this board. All 15 landed after the swap, so it is not a bound for cuts that hit a swap in progress, and it is not a safety claim.
- **One class R cut** (phase op_0_s2, cut 5): the run flagged an NV counter word below its floor and stopped. Afterwards both twin sectors read equal and still rising (no lasting rollback). The most likely cause is a bug in the test tool (it judged a later full-flash read before an earlier post-cut read), so this is inferred, not proven: the raw reads were not stored. The tool was fixed. The cut stays in the table as R and is not counted as a pass.
- **One class X cut** (phase op_1_s1, cut 6): the operator stopped the run on this cut (exception "Terminated"), so there is no result for it. It is counted as neither pass nor failure.

### Revert path: 4 test-mode cuts

Four more cuts ran in test-swap mode, aimed at op_0_s0, op_0_s2, op_1_s2 and finalize (one each). All 4 are class C: the old image was back. In all 4 the next boot found the revert still pending with no progress recorded, and then did the whole revert itself, so none of them is a confirmed interruption of a revert. Four cuts are far too few to conclude anything: 0 failures in 4 still allows a failure rate of up to 53 % (exact one-sided 95 % bound). The wear ledger then stood at 2,919 of 3,000, so the campaign stops here.

### Threats to validity

- **Coarse console timing.** The serial reader waited for 256 bytes or 0.2 s, so markers reached the PC in batches up to 0.2 s late. The calibrated windows show it: about 200 ms for three of the swap steps and 0 ms for the other four markers. 42 of the 80 completed cuts had a delay of 0 ms, and the last marker seen was the aimed one in only five of the nine phases. The nine phases are therefore not nine separate positions in the swap.
- **Instrumented BL2.** The bootloader under test prints UART markers (about 1 to 2 ms each) and has a test-only 3 s delay at start. Timing is not that of the product build.
- **Hub cut, not rail-measured.** Power is switched at a USB hub port from the PC. The PC-side latency (the duration of the switch command, median 21.4 ms) is measured; the real rail decay at the board is not. The cut method is `hub_power` (true power loss of board and debug probe), but where inside a flash operation it lands is statistical.
- **Test keys only**, product state Open, dummy provisioning.
- **Small n per phase** (9), so only large failure rates were likely to show up.
- **Class E (counter bump) is not exercised**: it needs a security-counter increase that makes the old image unbootable.
- **The secure-image path has not been run**, and the revert path has only the 4 cuts above. The main campaign (L15) holds only permanent swaps on the non-secure image. The 4 test-swap cuts (L16) and an 18-cut pilot (L17; 2 per phase, all class B) have their own rows and are not added to it. The 32 uninterrupted calibration swaps are not cuts and are not in the table.
- **A probe reset is not power loss.** Probe-reset runs test reset-time recovery only. They have their own rows (L13 and L14) and are never pooled with the hub cuts.
- **Hybrid verify time is dominated by ECDSA P-256, not by ML-DSA.** The stock software ECDSA P-256 check (p256-m) costs about 70.9 million cycles (284 ms) per verify and ML-DSA-65 about 3.94 million (15.8 ms), so the hybrid build is slightly slower than the baseline. Nothing here shows that post-quantum verification is faster; see [the results page](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p04-results-on-the-board/).

## Flash wear and the cap

Flash wear is the one thing in this campaign that is **not reversible**. Each cut on the non-secure image is estimated to erase each of the 6 scratch sectors about 3.5 times (7 in test-swap mode), and a cut on the secure image about 8.5 times. The cap is **3,000 scratch erases summed over the 6 sectors**, so a permanent-swap cut is charged 21 and a test-swap cut 42. The ledger stands at 2,919: 32 calibration swaps, 18 pilot cuts, 81 main cuts and 4 revert cuts. These are charged estimates, not counted erases. More cuts need a higher cap and an explicit go from the owner, and the endurance figure of the flash is to be checked in the datasheet first.

## Abort conditions

The campaign stops at the first F or G (after dumping the evidence), on any "Unexpected value" or "panic" line, when the option bytes differ from the expected values, when anything changes in the BL2 area or in the other image, when the ST-LINK does not come back within 10 s three times, after two tool errors, when more than 5 % of markers are missing, or when the wear cap is reached. Power is never cut while the option bytes differ or while a flash tool is running, because BL2 reprograms option bytes at boot if they differ from the expected ones. Cuts after the jump line are avoided.

## Recovery and safety

An F is not a brick in the Open product state, because access under reset stays available. Only test-signed images are used and the write protection stays on. If a cut leaves the board without a valid image, the recovery rewrites only the sectors that differ from the known-good dump outside the BL2 area, with verify, and expects the firmware ready line. A final restore checklist returns the board to its pre-session image.

Restore decision (24 December 2026): after the campaign the two NV counter words in the twin sectors had risen (one catches up the non-secure security counter, one counts writes of the counter area, not boots). The decision is to leave them as they are and not to write flash now. Writing them back would be a rollback, which is not wanted. The board stays on the marker build until the owner gives a go; the restore script gets a counter-aware check before any restore; a restore is never done in parts; a factory reset needs its own plan and the owner's go. source: project log, entry of 24 December.

## Statistical limits

- The cut time has jitter of tens of milliseconds from the PC side, so a flash erase of 1.3 to 2.9 ms cannot be aimed at. Short status writes cannot be aimed either; hits there are reported as chance.
- Each bound is an exact one-sided 95 % upper limit (Clopper-Pearson) for one row of the table with 0 failures, never a claim that the update is sound under power loss.
- The design asked for up to 300 cuts per phase; the wear cap allowed 9.

## What exists besides the cuts

The harness was first tested against a small software model of a swap-with-scratch bootloader (host test; not the MCUboot simulator and not a row of the table): 500 cuts with the correct model gave 0 F and 0 G; a deliberately buggy model that boots an unverified mixed slot produced class G in 139 of 500 cuts. This shows that the harness logic can detect the failure it is meant to detect. It says nothing about the real bootloader; the hub cuts above are the only power-cut evidence on a real board for this BL2. The three sections below cover the emulator runs, a spare-board run and the MCUboot simulator, each with its own limits.

## Emulator: cuts in a model of the chip, not on a board

Rows L05 to L12 cut this project's hybrid BL2 while it updates the non-secure image inside an emulator, a patched STM32H563 model (`m33mu`). The board has an STM32H573, so this is simulation, not evidence from silicon, and it says nothing about timing or supply decay.

- **Unmodified BL2, clean cuts (L05).** 40 cuts at points of a sample fixed in advance: all 40 recovered to the new image (here "recovered" means that BL2 validated both images and jumped; the non-secure application never ran) (failure rate at most 7.2 %, exact one-sided 95 % bound, for this model only). The uninterrupted run has 12,396 flash operations, of which 12,094 belong to the swap.
- **Chosen points, torn states and second cuts (L06 to L10).** All recovered to the new image. In L07 to L09 the torn state was written into the flash image; no operation was interrupted inside the emulator.
- **Positive controls (L11 and L12).** Two builds with a planted bug were cut in the same way, and the check failed in 16 of 40 and 10 of 40 cuts. So the method can see a broken swap.
- **Not covered.** No update of the secure image and no revert of either image was cut in the emulator (G5).

## Mid-swap evidence from a spare board: 6 of 16 probe resets

The only interrupted swaps seen so far on a board come from a different board and a different method. A second STM32H573I-DK, held as a spare, runs plain MCUboot (swap with scratch, test image, not the TF-M BL2 of this project). The tool `powercut-bench` reset the chip 16 times through the debug probe (`probe_reset_fast`) at a delay of 0 to 140 ms after the console line that announces the pending swap. In 3 calibration swaps the swap itself took about 260 ms (median) and ended about 336 ms after that line, so it starts roughly 77 ms after it. These are console arrival times on the PC, not measurements on the chip.

- **A probe reset is a warm reset, not power loss.** The supply stays on the whole time, so this tests reset-time recovery only.
- **Result: 16 of 16 recovered.** Delays of 0 to 80 ms (10 cuts) landed before the swap and the next boot did it cleanly; delays of 85 to 140 ms (6 cuts) landed inside the swap and the next boot resumed it. No brick, no rollback. The before/inside label comes from the console of the next boot, by a rule taken from the MCUboot source; that run did not store the console lines, so the labels cannot be re-checked from its log.
- **Reset latency.** The time to issue the reset command, seen from the PC, was 0.33 to 0.80 ms in the 16 cuts. In 5 calibration resets before them it was 0.27 to 0.29 ms (mean 0.27 ms). The moment the core really stops was not measured.
- **Same limit as above.** 0 failures in the 6 cuts inside the swap still allows a failure rate of up to 39 % (exact one-sided 95 % bound), on one board and one bootloader build that is not the one in this project.
- **Wear.** The wear ledger of that board stands at 1,187 of 1,200 sector erases, summed over all sectors (450 before this run, 737 charged for it). These are charged worst-case estimates, not counted erases. A further cut is charged 41, so no more fit under the cap.

## MCUboot simulator: a flash model, not hardware

The MCUboot simulator interrupts a boot between flash operations and checks that the next boot recovers. The counts are in rows L01 to L04 of the table above, one row per upgrade mode. They are for upstream MCUboot with **ECDSA** signatures (`sig-ecdsa`), not for ML-DSA-65: in each of the four modes 37 of 37 core tests passed. Torn-write cuts have their own column and are not part of n.

**ML-DSA-65 in the simulator: unverified, no counts given.** ML-DSA-65 was also added to the simulator (a separate local branch, 4 commits) and run. The full logs of those runs were not kept, and the short summaries that remain name no source commit, so the table lists them only as narrative (N1).

- **A model of flash.** Cuts fall between flash operations. In a torn-write cut, all but the last byte of the interrupted write is programmed; that test exists only for swap-move and only on the revert path. This is not evidence about a real STM32H5 flash.
- **Different from this project's BL2.** The runs in the table check ECDSA only. The ML-DSA-65 branch checks pure ML-DSA-65, the image carries the normal key-hash TLV and the key sits in the key table; it does not cover the per-image keys, the duplicate-TLV rejection or the hybrid mode of the BL2 on the board, and it is not the TF-M copy of MCUboot.
- **Tests that do not apply to a mode return early and still count as passed.** The double-interruption tests did not run in the ML-DSA-65 runs, nor in the ECDSA simulator runs: they return early without MCUBOOT_RUN_VERY_SLOW_TESTS, yet are counted among the 37 passed.
- Host x86-64 build with a test key: nothing here says anything about stack, timing or flash size on a board.
