+++
title = "Board validation of version 7: the adversarial pass"
date = '2026-12-10T00:00:00+01:00'
draft = false
description = "Design version 7 on the board: the reversible security tests, the adversarial pass of 9 and 10 December (what was tried, the result, the evidence file names), the tests that were inconclusive or not run, and the property table with satisfied, partial and not tested."
weight = 10

[params]
+++

After design version 7 was on the board, I attacked the platform from the position of an attacker who has root on the
Linux side, and in one test from an unprivileged user. This page says what was tried, what came out, and what did not
work. The findings that follow from it, with a rating each, are on
[the next page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/board-validation-dv7/b02-findings-of-the-adversarial-pass/).
The state is that of 10 December 2026. Everything here is a board result on one board; nothing is a statement about
other units. The scripts and logs are named by their path in the project repository, which is private, so a reader
cannot open them yet.

## The image

[Design version 7](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/method/m02-design-versions/)
is version 5 with an upgraded test master. Built on 9 December, timing met in all corners, worst setup slack 0.830 ns.
It was programmed over JTAG on the same day; after a physical power cycle it reports design version 7, the firewall
is enforcing and not locked, the generation is 0 and all counters are 0
(`results/board/dv7/after-power-cycle.txt`). The 27 functional tests of the stream acquisition project pass on a
rerun (27 of 27; the first pass stopped at 23 because one step leaves the fourth core offline until a warm reboot,
`results/board/dv7/suite-dv7.txt`, `suite-dv7-rerun.txt`).

## The security test suite on version 7

The same register-level suite as before, reversible phase only: 26 tests, 8 pass, 2 pass and reproduce a documented
limit, 8 partial, 8 not tested, none fail; 176 checks held, 0 failed (`results/board/dv7/security/`). The 8 tests
that did not run need a step that only a power cycle undoes, or a condition the board cannot give, such as slowing
down the memory behind the firewall. The partial ones stopped before such a step. This is the same picture as on
versions 3 to 5.

## The adversarial pass

The suite checks what I expected to break. The adversarial pass is a second set of tests, written to try the things
the suite does not do, on the real fabric path. Each one is a script with one or more logged runs in
`results/board/hsp-adv/` or `results/board/hsp-adv2/`. The numbers TEST-22 to TEST-35 are the numbers these tests
carry in the project's own test log. The 'T' names are the project's own.

| Test | What was tried | Result | Evidence |
|---|---|---|---|
| T3 | An unprivileged user (`nobody`) opens each of the 7 device nodes through which Linux reaches the platform and its buffers (UIO devices, a DMA proxy, a DMA buffer device and others) | **Refused 7 of 7** with a permission error. Root opens the same nodes. | `hsp-adv/t3.sh`, `t3-run1.txt` |
| T9, T9b | As root, erase the monitor's evidence with unauthenticated register writes | The monitor's pending bits, alerts, per-class counts, dropped count and event queue all read 0 afterwards. The firewall's own violation counters did **not** change. Finding 4. | `hsp-adv/t9.py`, `t9-run1.txt`, `t9b.py`, `t9b-run1.txt` |
| T1 | A DMA transfer from the processor subsystem (the MSS PDMA through a Linux DMA proxy) into a window the firewall denies to the fabric master | The transfer completed and the data was read back in the denied window. None of the firewall's counters moved. Finding 1. | `hsp-adv/t1.py`, `t1-run1.txt` to `t1-run4.txt` |
| T2 | A second fabric master (the acquisition DMA engine) aimed at a denied window | **Inconclusive.** The DMA engine never started from my Python port of its set-up (status stayed 0, no data moved). No bypass was shown, and no block was shown either. | `hsp-adv/t2.py`, `t2-run1.txt`, `t2-run2.txt` |
| A, B, C | Burst types (fixed, wrap, crossing a 4 KiB boundary) on the real fabric path; reads and writes at the limit of a rule, one past it, unaligned, in bursts; a denied 256-beat read | Limit edges gave the correct verdict in every case tried. A denied 256-beat read returned an error response, a last flag and all-zero data. A denied write wrote no byte outside the window. **A burst that starts inside an allowed rule and crosses into a denied one is not caught**: the firewall checks the range of the burst and has no notion of the 4 KiB boundary. The project's log marks this case inconclusive; the property table below carries it as not blocked. | `hsp-adv/tABC.py`, `tABC-run1.txt` |
| T5 | Sticky run of ST-POL-02: direct commit, then `DIRECT_COMMIT_DISABLE` | A direct commit works once, after the disable bit is set it is refused, and only a power cycle cleared it. 5 checks, 0 failed. Finding 3. | `dv7-t5/evidence/ST-POL-02.sticky.log` |
| T8 | Sticky run of ST-MB-05: lockout and `LOCK_N` | Lockout reproduced. `LOCK_N` was lowered to 1 by unauthenticated software, and authenticated UNLOCK attempts while locked were not rate-limited. 14 checks, 0 failed. Finding 2. | `dv7-t8/evidence/ST-MB-05.sticky.log` |
| T4 | A wrong key against PING and GET_STATUS, then authenticated policy commits (grant a scratch window, then deny again and restore the proven policy) | PING and GET_STATUS answered the same with the project's key and with an all-zero key. The commits were accepted and took effect, checked by a fabric read before and after, **using the project's own public test key, not a forged key**. No wrong-key commit was tried on the board. Finding 5. | `hsp-adv2/t6cap_t4.py`, `t6cap_t4-run1.txt` |
| T6 | A commit frame captured before a power cycle, sent again afterwards | Accepted the first time (the sequence number read back as 1); the identical frame sent a second time was refused. Finding 6. | `hsp-adv2/t6replay_t7.py`, `t6replay_t7-run1.txt` (capture half: `t6cap_t4.py`) |
| T7 | Two directly named sequence numbers, 0xFFFE then 0xFFFF | Both accepted. Every authenticated request after that was refused, including 0x0000 and 0x0001 (no wrap). Only the unauthenticated PING kept answering. Finding 7. | `hsp-adv2/t6replay_t7.py`, `t6replay_t7-run1.txt` |
| T10 | With monitor class 11 in the lockdown mask, one unauthenticated write of the software-report register | The mailbox went into lockdown and every request failed, including a good authenticated one and the unauthenticated PING. Only a power cycle was observed to clear it. Finding 8. | `hsp-adv2/t10.py`, `t10-run1.txt` |

All of these needed root, except T3, which is the test that an unprivileged user cannot do the same. The sticky runs
(T5, T8) and the ones that leave the mailbox locked (T7, T10) need a power cycle to undo, so they were run in a
window that ends with one. The board rules of the project still hold: nothing was done that a power cycle does not
undo, and no fuse, lock or debug setting was touched.

## What was not done, and what is not shown

- **T2 is inconclusive**, as the table says. It leaves the question of a second fabric master open.
- **The 4 KiB crossing** (A, B, C) is reported as found but is marked inconclusive in the project's log.
- **Measured boot and attestation (part E of the specification) were not feasible in this pass.** There is no result
  for it.
- **H3 to H6**, further board research items, are out of scope of this page and were not run.
- **Reboots are not proven spontaneous.** On some runs the board needed a reboot or a power cycle, for example the
  remoteproc step that leaves the fourth core offline until a warm reboot, and programming an image. I have no
  evidence that the board restarts by itself, and I have no test that would show that it does not.
- T4 does not show that a forged tag is accepted for a commit. It shows that PING and GET_STATUS do not check the tag.
- No negative controls run on the board, and one board only.
- A power-cycle-only recovery is what was observed. A lighter reset of one clock domain could not be tried, because
  the board has no software reset.

## The property table on the board

This is the project's board property table for version 7, from its test plan. The status of each requirement is the
worst status of the board tests mapped to it. The adversarial pass adds evidence but does not raise a requirement
above what the suite gave: a requirement is 'not tested on the board' when every test mapped to it stopped before a
step that a power cycle undoes. Three requirements are outside the register suite and are not in the table: SR-CR-1
(crypto vectors, simulation only), SR-RT-1 (the real-time benchmarks) and SR-BOOT-1 (boot hashes).

| Requirement | Board status, version 7 | What the adversarial pass added |
|---|---|---|
| SR-CC-1, concurrency | **Not tested** (3 tests, none ran) | nothing |
| SR-CR-2, invalid crypto requests | **Satisfied** | nothing |
| SR-FW-1, address range rules | Partial | Limit edges exact on the real path; a burst crossing 4 KiB into a denied area is not blocked |
| SR-FW-2, read and write permission | **Satisfied** | Rules per direction; limit inclusive, limit + 1 denied |
| SR-FW-3, denied access ends in an error, no side effect | Partial | Denied 256-beat read: error, last flag, zero data; no byte written outside |
| SR-FW-4, violation log and counters | Partial | Firewall counters not clearable by the monitor writes; the log can be drained |
| SR-FW-5, policy lock | Partial | MSS PDMA writes into a denied window: not covered (finding 1) |
| SR-KS-1, no key read-back path | Partial | nothing |
| SR-KS-2, zeroize and lockdown | Partial | One unauthenticated write can lock down everything (finding 8) |
| SR-MB-1, malformed requests | Partial | nothing |
| SR-MB-2, replay | Partial | Replay after a power cycle; sequence space used up by two requests (findings 6, 7) |
| SR-MB-3, lockout | Partial | `LOCK_N` lowered by unauthenticated software; UNLOCK not rate-limited (finding 2) |
| SR-MB-4, sequence errors | Partial | nothing |
| SR-MON-1, monitor events | Partial | Evidence erasable by root (finding 4) |
| SR-POL-1, authenticated policy change | Partial | Public test key authenticates commits; PING and GET_STATUS not checked (finding 5) |
| SR-POL-2, direct commit | Partial | `DIRECT_COMMIT_DISABLE` sticks until a power cycle (finding 3) |
| SR-POL-3, odd rule sets | **Satisfied** | nothing |
| SR-REG-1, register access | Partial | Unprivileged user refused on all 7 device nodes |
| SR-RST-1, reset and recovery | Partial | nothing |

Count: 3 satisfied, 15 partial, 1 not tested, out of 19. 'Satisfied' here means the board tests mapped to the
requirement all passed on this one image, not that the requirement is met in every state; 'partial' means the checks
that ran held or reproduced a limit, and something mapped to it could not run or showed a gap.

Records: `TEST_PLAN.md` of the project, regenerated by `scripts/board_property_table.py` from `results/board/dv7/`,
`dv7-t5/`, `dv7-t8/`, `hsp-adv/` and `hsp-adv2/`.

## What this validation does not show

- One board, one image, one run of each test unless the table says more. No statistics.
- It does not show that the design is secure where it passed. A refused test attack is a refused test attack.
- The platform is a research platform with test keys. The public test key is the key that authenticates commits on this
  board, so every finding about a key holder is a finding about anyone with root here.
- The formal proofs are on the source and are not a board result. The write channel of P1c on version 5 and the
  mutation M16 are still **undecided**, and the image on the board is not described as fully verified.
- A paper draft is in preparation. Nothing on this page is taken from it, and nothing is claimed as published.
