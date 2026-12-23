+++
title = "Power-cut tests (planned)"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "The design of the power-cut campaign during an image swap, the proof that the USB-port cut powers the board off, the outcome classes and the limits. In preparation: no cut result exists yet."
weight = 60

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

**Status: in preparation. No power-cut result exists, and nothing on this page except the power-off proof is a measurement.** The design below is the plan; the numbers in it are estimates until a calibration run.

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
| E | counter and image mismatch: **not exercised**, because it would need a security-counter bump that makes the old image unbootable |
| F | no valid image: no jump or ready line within 15 s |
| G | the running image's hash is not in the signed set, or the other image changed: it should have been rejected, a security failure |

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

## What exists today

The harness was tested against a software simulator of a swap-with-scratch bootloader (host test): 500 cuts with the correct model gave 0 F and 0 G; a deliberately buggy model that boots an unverified mixed slot produced class G in 139 of 500 cuts. This shows that the harness logic can detect the failure it is meant to detect. It says nothing about the real bootloader. The adapter for the real board is not yet written.
