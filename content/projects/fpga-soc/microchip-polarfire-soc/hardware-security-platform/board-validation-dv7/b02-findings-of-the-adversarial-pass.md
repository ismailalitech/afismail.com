+++
title = "The eight findings of the adversarial pass, each with a rating"
date = '2026-12-10T00:00:00+01:00'
draft = false
description = "The eight numbered findings in the project's threat model after the adversarial pass on design version 7: what was seen on the board, the evidence file, and whether I rate it by design, a known limitation, or should be fixed."
weight = 20

[params]
+++

These are the findings numbered 1 to 8 in the project's threat model after
[the adversarial pass on version 7](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/board-validation-dv7/b01-board-validation-of-dv7/).
Each was seen on the board. The rating is mine, and it is one of three:

- **By design.** The behaviour is the intended one. Nothing to change in the platform.
- **Known limitation.** It was already written down, in the limits or in the simulation tests. The board reproduces
  it. Closing it needs something outside this platform or a decision I have not made.
- **Should be fixed.** A gap in the design that a change inside the platform would close.

All eight need root on the Linux side or a holder of the project's key, which on this board is a public test key.
The unprivileged user was refused on every device node (T3).

## Summary

| No. | Finding | Rating |
|---|---|---|
| 1 | The processor subsystem's own DMA is not seen by the firewall | Known limitation, by design given the wiring |
| 2 | `LOCK_N` can be lowered by unauthenticated software; UNLOCK guessing is not rate-limited | **Should be fixed** |
| 3 | `DIRECT_COMMIT_DISABLE` is sticky until a power cycle | By design |
| 4 | The monitor's evidence can be erased by root; the firewall's counters cannot | **Should be fixed** (monitor); firewall counters are as intended |
| 5 | PING and GET_STATUS skip the tag check; commits were tried with the public test key only | Known limitation |
| 6 | A captured commit frame is accepted again after a power cycle | Known limitation, by design given the only reset path |
| 7 | Two requests naming the top sequence numbers use up the whole sequence space | **Should be fixed** |
| 8 | One unauthenticated write plus a lockdown mask stops every mailbox service | **Should be fixed**, high impact |

## 1. The processor subsystem's DMA bypasses the firewall

A DMA transfer by the PDMA of the processor subsystem, driven from Linux through a DMA proxy, wrote a page into a
window that the firewall denies to the fabric master. The transfer completed, the data was read back, and the
firewall's write and read violation counters did not move. The firewall sits on the fabric-side port. A master inside
the processor subsystem reaches the same memory by a path it was never wired onto.

Rating: **known limitation, by design given the wiring.** Closing it needs the protection unit of the processor
subsystem or the boot firmware to configure that master, which is outside the firewall's RTL and registers. The impact
is a full and silent bypass of a denied window, so it matters; it is not something a change in the firewall reaches.
Evidence: `results/board/hsp-adv/t1.py`, `t1-run4.txt`.

## 2. `LOCK_N` and the tag-guess limit are partly enforced

What holds: after N bad tags in a row the mailbox locks, every opcode but an authenticated UNLOCK is refused, and
the monitor is told. What the sticky run showed on version 7: `LOCK_N` is an unauthenticated register, so
unauthenticated software can lower it to 1 and make the lockout trivial to trigger; and once locked, authenticated
UNLOCK attempts are not rate-limited beyond the lockout itself, so guessing a tag against UNLOCK has no further
throttle. The second point was already a note in the simulation requirements.

Rating: **should be fixed.** `LOCK_N` should need the same authentication as a policy or key operation, and UNLOCK
needs a limit. Both are design gaps, not limits of the hardware. Evidence: `results/board/dv7-t8/evidence/ST-MB-05.sticky.log`
(14 checks, 0 failed). Restoring `LOCK_N` needs a power cycle.

## 3. `DIRECT_COMMIT_DISABLE` is sticky

Once software sets `DIRECT_COMMIT_DISABLE`, or the firewall lock, direct policy commits and the staging bank are
refused and stay refused. Only a power cycle was seen to clear it. The board has no software reset of one clock
domain, so the run could not separate a reset of the policy domain from the whole-board reset a power cycle does.

Rating: **by design.** This is the intended one-way step from bring-up to production use. What remains is
operational: on this board I cannot show a lighter reset than a power cycle. Evidence:
`results/board/dv7-t5/evidence/ST-POL-02.sticky.log` (5 checks, 0 failed).

## 4. The monitor's evidence is erasable by root

As root, unauthenticated writes to the monitor's pending, alert, count-clear and dropped-count registers, and
draining the event queue, emptied the pending bits, the alerts, every per-class count and the dropped count. None of
these registers checks a tag. The firewall's own violation counters are separate registers and were not cleared by
the same sequence.

Rating: **should be fixed** for the monitor's event path. A record that the privilege level under suspicion can wipe
does not do what the monitor is for. The firewall counters behave as intended and need no change. Evidence:
`results/board/hsp-adv/t9.py`, `t9b.py`, `t9b-run1.txt`.

## 5. PING and GET_STATUS are not tag-checked

PING and GET_STATUS gave the same successful answer with the project's key and with an all-zero key. This reproduces
on the board what the simulation tests already document: those two opcodes are neither authenticated nor
sequence-checked, and a replayed PING is answered. Separately, authenticated policy commits (grant a scratch window,
then commit an empty rule set to deny it and restore the proven policy) were accepted and took effect, checked by a
fabric read before and after. They used the project's own **public test key**, the documented reset key of key slot 0.
**They did not use a forged or guessed key, and no commit with a wrong key was tried on the board.** So this test does
not show that a forged tag is accepted for a commit. It shows that the public bring-up key authenticates commits as
designed, and that the two opcodes skip the check.

Rating: **known limitation.** The PING and GET_STATUS behaviour was documented in simulation. A real secret in key
slot 0 before any real use is an existing open item of the threat model, not something shown bypassable here.
Evidence: `results/board/hsp-adv2/t6cap_t4.py`, `t6cap_t4-run1.txt`.

## 6. A captured commit frame replays after a power cycle

A commit frame (empty rule set, generation 0, sequence 1) captured on the host before a power cycle was accepted when
sent after it; the sequence number read back as 1 and the generation had restarted at 0. Sending the identical frame
again was refused. This is the replay gap already written in the limits ("a request captured before a reset of both
clock domains is accepted again after it"), now reproduced with a real captured frame across a real power cycle.

Rating: **known limitation, by design given the only reset path.** Sequence and generation state is volatile.
Closing it needs the sequence state kept across a reset, or a rule that a power cycle is followed by a change of the
authentication key. Evidence: `results/board/hsp-adv2/t6replay_t7.py`, `t6replay_t7-run1.txt`.

## 7. Two requests use up the sequence space

The mailbox accepts a sequence number if it is greater than the last one. It does not need it to be the next one. An
authenticated requester can name 0xFFFE and then 0xFFFF directly; both were accepted. After that every authenticated
request was refused, including a legitimate commit at 0xFFFF and the numbers 0x0000 and 0x0001, so the counter does
not wrap (which is correct: wrapping would be a replay path). Only the unauthenticated PING kept answering. This is
two requests, not 65,535 in a row.

Rating: **should be fixed.** Anyone with a valid key, which on this board means anyone with root, can deny every
authenticated mailbox operation until a power cycle. A 16-bit counter that can be jumped is too easy to exhaust to
be the only anti-replay measure, whether or not the key is secret. Evidence: same files as finding 6.

## 8. One unauthenticated write can stop the whole mailbox

With the monitor's lockdown mask including class 11, the software-report class, one unauthenticated register write
of that report put the mailbox into lockdown. Every request after it failed: a good authenticated AES request, an
authenticated status request and the unauthenticated PING. Only a power cycle was observed to clear it. The
simulation tests already note that the software-report class is unauthenticated and can zeroize keys when it is in a
lockdown mask; the board shows a stronger result, because every opcode stops, not only the keys. Both writes need
the root-level register access that the whole threat model assumes; an unprivileged user cannot do it (T3).

Rating: **should be fixed, high impact.** It is the cheapest finding to trigger and the most complete in effect.
Evidence: `results/board/hsp-adv2/t10.py`, `t10-run1.txt`.

## What the ratings do not say

- They are my ratings of a research platform, not a severity score.
- Four findings (2, 4, 7, 8) are marked as to be fixed. None is fixed yet, and no later design version contains a
  fix. Whether to change the design is a decision that is still open.
- Findings 1, 5 and 6 are limits that were known. What the board adds is that they are reproduced on hardware.
- The write channel of P1c on version 5 and the mutation M16 stay **undecided** in the formal checks. A fix for any
  finding above would need its own proof and its own board run.
