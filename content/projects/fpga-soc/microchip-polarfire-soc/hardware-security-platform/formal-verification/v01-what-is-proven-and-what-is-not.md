+++
title = "What is proven, for which profile, and what is not"
date = '2026-12-08T00:00:00+01:00'
draft = false
description = "The formal checks of the firewall's policy load, the mailbox link and the crypto control block: tools, model scope, each property, the planted-bug checks, and the status for design version 3 and both build profiles of version 4."
weight = 10

[params]
+++

Three parts of the platform have formal checks: the firewall's policy load, the mailbox side of the link to the
firewall, and the control logic of the crypto block. This page says what each model contains, what was proven in it,
and what is undecided. All of it ran on the PC. Nothing on this page is a board result, and no statement here reaches
further than the model it names.

## Status in one table

| | Version 3 | Version 4, `BRINGUP = 1` | Version 4, `BRINGUP = 0` |
|---|---|---|---|
| Where it is | Was on the board | Was on the board until 8 December | Production profile, not built |
| Firewall sources checked | commit `d243bce` | commit `0859955` | commit `0859955` |
| Properties P1 to P10 and P4r | Proven | Proven | Proven |
| P1c, the reference decision equals the firewall's decision | Proven | **Proven by joint induction** | Proven |
| Planted bugs found, of 25 | 24, one undecided (M16) | 24, one undecided (M16) | 19, five do not apply, one undecided (M16) |
| Cover goals | All reached | All reached | All reached except three that do not apply |

So the firewall decision check, P1c, is proven in the formal model on all three columns, and the properties are
complete apart from the proof of M16, which is covered by simulation only. For the image that is on the board, the bring-up profile of version 4, P1c needed a joint
induction with six structural helper invariants, and the direct check still times out. M16 is open, the mailbox link
is checked to a bounded depth only, and the proofs are on the source, not on the placed design, so I do not describe
that image as fully verified.

Records: [version 3 proofs](/hsp/evidence/formal-policy-dv3-prove.txt),
[version 3 covers and planted bugs](/hsp/evidence/formal-policy-dv3-cover-mutate.txt),
[version 4 bring-up proofs](/hsp/evidence/formal-policy-dv4-bringup1-prove.txt),
[version 4 production profile, all groups](/hsp/evidence/formal-policy-dv4-bringup0.txt) (formal).
In these files a line starts with PASS when the outcome is the expected one; for a planted bug that means a
counterexample was found.

## Tools

Yosys 0.33, SymbiYosys, Z3 4.8.12, and `yosys-abc` for the bounded runs, the cover goals and one proof by property
directed reachability. Icarus Verilog 12.0 for the two simulation lines in the result files. Z3 is the only SMT
solver that works in this installation, so every k-induction proof depends on one solver.

## Firewall policy load

### The model

- The firewall module, unmodified, with its default parameters: 38-bit addresses, 64-bit data, eight rules. Nothing
  was reduced or abstracted.
- The properties live in one file that the script inserts before the module's last line in a copy of the source; the
  script checks that exactly one line differs. Yosys 0.33 has no `bind`, so this is how the properties see internal
  state.
- No assumption on the AXI master or the memory side: valid may drop, ready is free, illegal bursts are allowed. No
  assumption on the register bus.
- The policy request and its data are free inputs. The mailbox is not in this model.
- A reference decision is written separately from the firewall's own address check. The proofs compare the two.
- Reset is low in the first cycle and high afterwards. A reset in the middle of operation is not modelled.

"Proven" below means: for every reachable state and every input sequence the assumptions allow, with no depth bound,
by k-induction, except P6, which is by property directed reachability.

### The properties

| Property | What it says |
|---|---|
| P1 | The active rule bank equals the last committed policy in every cycle, and no address is accepted in the cycle of a swap |
| P1c | After every accepted address, forward or deny equals the reference decision on the active bank of that cycle. Proven in two steps: the address span, then the verdict |
| P2 | The active bank changes only in a swap, with both channels idle and nothing in flight, as one whole copy |
| P3 | A denied transaction never shows a valid on the memory side. A forwarded one carries the address, length, size and id that were checked. A denied write gets one error response; a denied read gets all its beats with error and zero data |
| P4 | A load is accepted only if it names the current generation. Any other is refused and changes nothing |
| P4r | After a load is accepted, the same request never names the current generation again, with no exception at the counter's top value |
| P5 | Lock and direct-commit-disable are sticky. After either: no direct commit, the staging bank is frozen, and the active bank changes only to an accepted request |
| P6 | A pending load completes within 7 cycles for bursts of up to 4 beats and within 19 for bursts of up to 16. The bound is exact: one cycle less has a counterexample |
| P7 | The staging bank is frozen while a load is pending, and a swap installs exactly the accepted request |
| P9 | One acknowledge and one event per request. The generation goes up by one per swap and never otherwise. A withdrawn request never swaps |
| P10 | Events, counters and the violation log follow the reference verdict of every address, whatever the commit state |

There is no P8: it covered the checksum of the first design, which was removed.

P6 holds under a stated assumption about the environment: the memory side is always ready and answers at once, and the
master does not stall. Other burst lengths, slower handshakes and a general formula are not proven. P9 assumes that
request and data are held until the acknowledge. The mailbox check below covers that assumption on the mailbox side.

### P1c on the bring-up profile

P1c has two steps. The first, that the reference and the firewall compute the same address span, is proven on all
three columns. The second, that the verdicts are equal given equal spans, is proven on version 3 and on the production
profile of version 4. On the bring-up profile of version 4 the direct check was undecided:

- Z3 timed out after 30 minutes, and again after 1.5 hours
- Property directed reachability made no progress in 50 minutes
- Split into a write-channel and a read-channel check, each with Z3 for 30 minutes: the base case passes and the
  induction step times out, for both

No counterexample was found. Undecided is not a failed proof and not a passed one.

Then, on 8 December, a new task proved the two verdicts together with six structural helper invariants about the
write-channel and read-channel state of the firewall, by k-induction of depth 2, with Z3 in 17 minutes. The helper
invariants are proven in the same induction, and the equality of reference and firewall decision is not assumed. The
address-span property it relies on is proven separately. The check can fail: with the write verdict deliberately
changed (a write allowed without the denial condition), the same task fails on the named property. The plain task,
without the helper invariants, still times out. So P1c is proven on this profile in the formal model, by a
different route than on the other two columns. Record: [joint induction run](/hsp/evidence/formal-policy-dv4-p1c-eqbg.txt).

### The planted bugs

A proof that passes can be empty. To check that the properties can fail, the script builds 25 copies of the firewall
with one bug each and expects the named property to produce a counterexample within 30 cycles. Examples: a swap while
the read channel is busy, a denied write forwarded to memory, a request for an older generation accepted, a partial
swap that mixes two rule sets, an address forwarded that is not the one checked, a withdrawn request that still
swaps.

- **M16** is a write limit check that is one byte too wide. It is undecided on every version: no counterexample and no
  proof. Three engines ran for 60 minutes on version 3 without progress. It was found on the earlier checksum design; on the present design
  the formal question is open. On 8 December a simulation check was added for that exact edge, on the write channel of
  the merged version 4 source: a burst whose last beat ends one byte past the limit must be denied, and one that ends at
  the limit must be allowed. With the M16 fault in the design this check fails, so the fault is detected by simulation;
  the security test suite then has 39 of 39 negative controls detected and 334 checks, none failing. That is coverage by
  simulation, for one channel, and not a proof.
- On the production profile, five planted bugs do not apply: M04, M08, M09, M14 and M24 put a fault into the direct
  commit or the staging bank, which that profile does not contain. The result file marks them, together with three
  cover goals for the same code, as not as expected, which is correct for a profile without it.

28 cover goals show that the situations the properties talk about are reachable: a swap during a burst, an address
right after a swap that the new policy allows and the old one denied, a replayed request refused after lock, a full
log, and so on.

### What this does not show

- Nothing about the firewall on the board beyond the source text: the proof is on Verilog, not on the placed netlist.
- The register bus bridge between the two clocks is not in the model.
- A reset during operation.
- The write channel of P1c on version 5 (see below).

## Mailbox link

The firewall model takes the policy request as a free input. A second harness checks the mailbox side: eight properties
on the mailbox module, with the crypto block, the register bus and the firewall's answers as free inputs.

They say that the policy data is stable while the request is high, that it equals the words that were sent to the
crypto block for the tag check, that the request rises only after the crypto block answered that check with success,
only for the policy opcode and a sequence number above the last one, never into a standing acknowledge, and that it
ends after a timeout.

**This is bounded only.** No counterexample from three fixed start states, to depths of 26, 30 and 12 cycles. Seven of
seven planted bugs are found and three cover goals are reached. A k-induction run did not converge in 25 minutes. So
it is not a proof for all reachable states. The model uses a timeout of 6 cycles where the design has 4096, and the
clock crossing between mailbox and firewall is not modelled; that crossing rests on the stability property, on one
timing constraint, and on the board runs.

## Crypto control block

### The model

The control logic of the crypto block, with the AES and SHA cores as free inputs. Whatever a core could return is
covered, and what the cores compute is not checked here: their correctness rests on the 3000 published vectors per
run in simulation.

| Check | What it says | Result |
|---|---|---|
| No read-back | Two copies of the block that differ only in their secrets: key slots and the buffers that hold key material. Everything an observer can see stays equal for ever: the answer stream, the other registers, and the inputs of the cores except the AES key input and the SHA block input | Proven |
| No path | A structural search of the netlist: no path from a key register to any output except those two core inputs | Holds |
| Zeroize | After a zeroize request, and after the zeroize command, all secrets are 0, stay 0, and cannot be loaded again | Proven |
| Counter, protocol | The challenge counter never goes back; seven interface assertions | Proven |
| Two cover goals | The no-read-back and zeroize properties are not empty | Reached |
| Four planted bugs | A leak into the answer stream, a structural leak, an incomplete wipe, a counter that steps back | Each found |

Record: [the run of 8 December](/hsp/evidence/formal-crypto.txt) (formal).

### The firewall of version 5: 32-bit generation

Formal model, firewall source of version 5, `BRINGUP = 1` as built. The properties P1 to P7, P9, P10 and P4r are proven with the
32-bit generation; the cover goals are reached; the simulation lines pass; 24 of the 25 planted bugs are found. A dv5 variant
of the planted bug M03 (a missing saturation check on the counter) is found when the counter is preset to the value just below the
limit, and the copy without the bug has no counterexample. M16 is undecided as a proof and covered by simulation on the write
channel. **P1c:** the read channel is proven (40 minutes). The write channel is not decided: the joint proof and the write-only proof
timed out at 50 minutes, a retry with a 2-hour limit also timed out, and in each case the base case passes. So the firewall of
version 5 is proven except for the write channel of P1c, and the image on the board is not fully verified.

The production profile of version 5 (`BRINGUP = 0`, not built and not on the board) was checked the same way: all proofs pass, including the
verdict of P1c for both channels, and the cover goals and planted bugs are as expected. Eight lines do not apply, because the code they
target (direct commit and staging) is compiled out in that profile, and M16 stays undecided as a proof. The image on the board is the bring-up
profile, so this result is about a design that is not on the board.

### The kept hash states, version 5

Version 5 turns on a cache: the control block keeps the two intermediate hash states of the last tag key, so the
next tag check needs two compressions fewer. Those states are as good as the key for forging a tag, so they joined the
secret set of the model.

- **Zeroize** is proven with them in the secret set. A fifth planted bug, a wipe that misses them, was found on
  7 December; that check takes about 55 minutes and was not part of the run of 8 December, where it was stopped for
  lack of memory.
- **No read-back** first failed on 7 December. The cause was the model, not a leak that was shown: on a cache hit the
  working hash register is loaded from a kept state, and the model counted that register as public. The model now
  treats it as secret while it holds a value derived from a kept state. For the induction to close it needed an
  invariant about the states the control logic can be in. That invariant is code for the formal tool only: it sits
  behind a macro and is not synthesised. With it, no read-back is proven on 8 December.

What that result is: no read-back of the kept states is proven **in the formal model of the control block**, with the
cache on. What it is not: a result about any image. The cache is not in the images of versions 3 and 4, so it is not on the board,
and version 5 is on the board since 8 December, with the proof status above.

### What this does not show

- The correctness of AES, SHA-256 or HMAC.
- Anything outside the control block: the mailbox in front of it and the top level are not in this model.
- Timing or power side channels. The model compares values per clock cycle and nothing else.
- That keys cannot be learned in other ways: they are loaded in clear text over the register bus.

## Open

- The write channel of P1c on version 5
- M16 by proof, on every version; it is covered by simulation on the write channel only
- An unbounded proof of the mailbox link, and the clock crossing
