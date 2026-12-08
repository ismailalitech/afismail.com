+++
title = "The design versions and the reason for each"
date = '2026-12-08T00:00:00+01:00'
draft = false
description = "Design versions 1 to 5 of the fabric image in order: what changed in each, why, what was tested before it was built, and which ones were on the board."
weight = 20

[params]
+++

A design version is one build of the complete fabric image: the reference design of the board, the acquisition blocks
of the [stream acquisition project](/projects/fpga-soc/microchip-polarfire-soc/pfdaq/) and the platform. The version
number is written into the image and read back over JTAG after programming. This page lists them in order. The state
is that of 8 December 2026.

## Summary

| Version | What it is | Built | On the board |
|---|---|---|---|
| 1 | First complete build, to see timing and area | 6 December | No |
| 2 | First image for the board | 7 December | 7 December, replaced by 3 |
| 3 | Interrupts routed, two monitor classes connected, a counter limit fixed | 7 December | 7 December, replaced by 4 |
| 4 | Bring-up profile as a build parameter, three measurement registers in the firewall | 7 December | Since 7 December |
| 5 | 32-bit policy generation, cheaper tag check on by default | 8 December | Since 8 December |

## Before version 1: 6 December

The blocks were written and simulated one at a time: the firewall, a test master, the mailbox, the monitor, then the
crypto block from the second work stream. Two decisions from that day shaped everything after it.

- **The policy change.** The first firewall had one rule bank written by software. The project direction became a
  comparison with the chip's own protection unit on one question: how a policy is changed while traffic runs. So the
  firewall got a staged and an active bank and an atomic swap.
- **The policy inside the authenticated request.** The first swap was authorised by a checksum over the staged bank.
  The security tests and the formal checks found weaknesses in that design before anything was programmed on the board,
  and it was replaced: the rules now travel inside the authenticated mailbox request, bound to the firewall's
  generation counter, with deny-all at reset. The checksum is gone.

Source: `PROGRESS.md`, `docs/policy-commit.md`, `docs/policy-commit-review.md`.

## Version 1: a build to read the reports

Built from the sources just before the policy change above was complete. Its purpose was the timing and utilisation
reports of the first full place and route. It was not programmed, and no figure on the site comes from it.

## Version 2: the first image on the board

- **Why.** The first version whose sources had passed every simulation and the security tests in simulation.
- **Build.** Timing met in all corners; 50,568 LUTs (54.07 %), 29,284 flip-flops (`build_full2.out`).
- **Board.** Programmed over JTAG on 7 December with the previous image kept as the way back
  (`results/board/program-dv2.txt`).
- **Measured on it.** The first board run of the security tests, a short run of the test master, and the crypto
  comparison through the mailbox, which is still the only one (`results/board/crypto-compare-dv2.csv`).
- **What it showed.** A defect in my own Linux tool, not in the fabric: a 32-bit register write through the memory
  map was issued as four byte writes, so the register ended with one byte on all four lanes. Enabling the firewall
  with that tool would have switched it off. The tool now does one 32-bit store through a small C library.
- **What it lacked.** The three interrupt outputs of the platform ended at the wrapper and were not routed to the
  processor. Two of the monitor's event classes had no source. The policy generation, a 16-bit counter, stopped at
  its top value, and a request naming that value was then accepted every time it was presented.

## Version 3: interrupts and two fixes

- **Why.** The interrupt measurements on the fourth core need an interrupt, and the two defects above were known.
- **Changes.** Monitor, firewall and mailbox interrupts are routed to three fabric-to-processor interrupt lines.
  Monitor classes 9 and 10 are driven by the crypto block's error codes: a refused key use and an illegal state. A
  request naming the top generation value is never accepted.
- **Before the build.** A new testbench for the board wrapper with its interrupts (31 checks), all simulations again,
  the security tests in simulation (26 tests, 332 checks, 38 of 38 negative controls), and the formal proofs of the
  policy load, now including the property that no request is ever accepted twice.
- **Build.** The first build failed timing on one path, by 0.765 ns: the 512-bit policy word from the mailbox clock
  to the firewall clock. That bus is held still by the mailbox while a request crosses three flip-flops, so the tool
  had timed a path that is not sampled when it changes. I gave it a 12 ns bound in a constraint file and wrote the
  reasoning there; no image was exported from the failed build. The second build met timing in all corners: 50,788
  LUTs (54.3 %), 29,426 flip-flops, worst setup slack 0.299 ns (`results/synth/dv3-build-summary.txt`,
  `dv3-first-build-timing-violation.xml`).
- **Board.** Programmed on 7 December (`results/board/program-dv3.txt`). The reversible phase of the security tests
  ran, and the monitor counted a refused key use on the board for the first time. The first runs of the real-time
  agent were on this version.
- **Left out on purpose.** A request captured before a reset of both clock domains is accepted again after it. No
  state in the fabric survives a reset, so this needs a fresh value per boot from an entropy source; it is a later item.

## Version 4: a production profile as a parameter, and probes

- **Why.** A review of versions 2 and 3 found that the authenticated policy load can be walked around without any
  replay. After every reset, software can clear the firewall's enable bit or install a policy directly, until software
  sets the lock, and a warm reboot is a reset. The same review found that the board could not measure how long a
  policy load is pending.
- **Changes.** A build parameter, `BRINGUP`. With 0, the enable bit can be set but not cleared, and the staging bank
  and the direct commit do not exist: the authenticated load is the only way to change the policy. With 1, the
  bring-up paths stay, because the measurements need them. Three read-only registers in the firewall count how long
  a load was pending and how long an address phase was held by one. The crypto block got two parameters for a cheaper
  tag check, left off.
- **Build.** With `BRINGUP = 1`. Timing met in all corners: 50,799 LUTs (54.32 %), 29,506 flip-flops, worst setup
  slack 0.901 ns (`results/synth/dv4-build-summary.txt`).
- **Board.** Programmed on 7 December (`results/board/program-dv4.txt`). After the power cycle the firewall reported
  its new version register and the three new registers read 0 (`results/board/dv4/d2-probes.txt`). The 27 functional
  tests pass and the security tests give the same counts as on version 3. The firewall overhead and the three
  real-time sessions were measured on it.
- **What is not on the board.** The production profile. The image on the board is the bring-up profile, and that is
  the profile for which P1c was proven only by a joint induction with helper invariants; see
  [the formal page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/formal-verification/v01-what-is-proven-and-what-is-not/).
  The cheaper tag check is not in this image either.

## Version 5: on the board since 8 December

- **Why.** The 16-bit generation is used up by 65,535 policy loads, which a measurement with many loads per second
  reaches in seconds. And the tag check is most of the time a mailbox request spends in the fabric.
- **Changes on its branch.** A 32-bit generation. The two crypto parameters on by default: the control block keeps
  the two intermediate hash states of the last tag key and reuses them, and the hash core does two rounds per clock.
- **State.** Simulated on the branch (`docs/dv5-scope.md`, `results/sim-dv5/`). The programming file was built and
  exported on 8 December. After place and route it uses 50,283 four-input LUTs (53.8 % of 93,516) and 30,039
  flip-flops, and the setup and hold checks over all corners are met
  ([build summary](/hsp/evidence/dv5-build-summary.txt)). It was programmed on the evening of 8 December and verified; after a power cycle it reports design version 5 and the
  functional and security tests give the results on the main page. The mailbox sequence number is still 16 bits. A second image, the same source with the
  firewall removed from the data path, was also built (44,763 LUTs, 25,944 flip-flops;
  [build summary](/hsp/evidence/dv6-build-summary.txt)), to be the no-firewall baseline for the overhead measurement; it
  has not been programmed.
- **Formal.** The property that the kept hash states cannot be read back is proven in the formal model of the
  control block only. The firewall proofs with the 32-bit generation are in the formal page: all proven except the
  write channel of P1c, which is undecided.

## What this timeline does not show

- A version on the board is not a verified version. What is proven for which sources is on the formal page.
- Versions 2 and 3 were on the board for hours, version 4 for about a day so far. Nothing here is a statement about long operation.
- Every change of version on the board was reversible: the previous image was kept and programmed back in the same
  way. No fuse, lock or debug setting was changed.
