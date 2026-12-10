+++
title = "Hardware security architecture and FPGA-based root of trust on PolarFire SoC"
description = "An experimental security subsystem in the FPGA fabric of a PolarFire SoC: a memory firewall on a fabric bus master, an authenticated mailbox, a security monitor and a small crypto block. Simulated, checked formally in part, built, and running on the board as design version 7; the board tests cover the reversible phase and an adversarial pass, and the real-time measurements are partial."
date = '2026-12-07T00:00:00+01:00'
draft = false
weight = 30

[params]
  project = true
  # Shown first among the projects on the home page.
  featured = true
  status = "In progress"
  platform = "Microchip PolarFire SoC"
  problem = "On a chip that joins processor cores and FPGA fabric, logic in the fabric can read and write memory as a bus master. The processor's own protection does not apply to it, so something else has to decide what that master may touch, and record what it tried."
  role = "Designing and building the platform: the threat model and requirements, the firewall, mailbox and monitor, the integration and build, the Linux-side tools, and the tests. The crypto block and the register-level security tests were built in the same project by a second work stream."
  result = "So far: every block passes its simulation; the simulated security test suite runs 26 tests with 332 checks, none fail, and all 38 negative controls are detected; the complete fabric design meets timing after place and route. Design version 7 is programmed on the board (versions 3, 4 and 5 before it), and an adversarial pass on it produced eight findings, four of which I rate as to be fixed and none of which is fixed yet. There, the reversible phase of the security tests ran 26 tests with 176 checks and no failure (8 pass, 2 document a limit, 8 partial, 8 not tested), and the board's 27 functional tests pass with the platform in the fabric. Through the mailbox on version 5, streamed SHA-256 is level with OpenSSL on one processor core (about 7 MB/s) and AES-128 is about three times slower; on version 4 the tag check cost about half of each request. With the firewall enabled and with it switched off, 256 and 64 bursts show no measurable difference in cycle count on the board. Real-time behaviour on the supervisor core is only partly measured: idle period jitter has preliminary figures, and interrupt latency and jitter under load have none yet."
  hardware = "Microchip PolarFire SoC Discovery Kit (MPFS095T): one E51 and four U54 RISC-V cores, FPGA fabric, 1 GB DDR4"
  tools = "Libero SoC 2026.1, Icarus Verilog, SymbiYosys, Yosys, Z3, OpenSSL 3.2.6, Python"
  action = "/resources/hsp-explorer/"
  action_text = "Explore the architecture"
  parts_note = "Each part goes into one side of the project in detail, with the evidence and with what that evidence does not show."
  toc = true
+++

## Status

In progress. This page states what exists on 10 December 2026 and marks each result by where it comes from:
**simulation**, **formal**, **build** (synthesis or place and route on the PC) or **board**. Anything not listed as
measured is pending. The repository is private and nothing is offered for download yet.

Design version 7 of the platform is programmed on the Discovery Kit and runs there since 9 December; versions 3, 4
and 5 were on it before, and the results below say which version they come from. The functional tests and the board
security tests were repeated on versions 5 and 7 with the same outcome (see Board). The board tests so far are the
reversible phase only: nothing that needs a power cycle to undo was set, so 8 of the 26 security tests have not run on
the board.The formal checks of versions 4 and 5 are only partly complete (see Formal). The real-time measurements on the supervisor core are partial: see Real-time
behaviour on the board.

On 9 and 10 December I ran an adversarial pass on version 7 from the position of root on the Linux side. It confirmed
that the processor subsystem's own DMA is not seen by the firewall, and it produced seven more findings,
for example that two requests can use up the whole mailbox sequence space and that one unauthenticated register write
can stop the mailbox. One test (a second fabric master) was inconclusive. See the board validation of version 7. A
paper draft is in preparation; nothing in it is published.

**Later on 10 December, design version 8.** Six of the findings above are fixed in simulation and formal checks
(mailbox sequence counter bounded to a forward window with an authenticated reseed, LOCK_N and UNLOCK backoff
authenticated, the monitor's own event counters no longer clearable by a register write, the authenticated
SW_REPORT path, and the firewall generation widened from 16 to 32 bits); all five of the non-generation fixes
were then confirmed on the board (design version 8b, the production profile) - a sequence jump to the top of the
space is now refused and recovers only through the authenticated reseed, LOCK_N and UNLOCK backoff hold up as
designed, the monitor's event counters survive the same clear sequence that used to erase them, and the
software-report write is now a no-op. The production profile (the build that removes the bring-up-only firewall
paths) is now built and is the image on the board. Checking those same fixes directly against the RTL and the
board, rather than assuming the fix closes what it targets, found three more findings: the sequence check
answers before the tag check runs, so a caller with no key can locate the last accepted sequence number by the
error code alone; the monitor's own lockdown mask (which events zeroize the keys) is still an unauthenticated
register, with no production-profile parameter to close it, reproduced directly on the board; and most notably,
the production profile does not survive a reboot, also reproduced on the board - every reset returns the
mailbox's key to the public test key this project itself publishes, and root can commit a policy with it before
anything reloads a real one. The [architecture explorer](/hsp/explorer/) and the
[decisions and limits page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/decisions-and-limits/)
carry the current state; the numbers below are version 7's own board results, not repeated here.

The parts listed above go into detail: how each number was measured and what the design versions are, the formal
checks per profile, the real-time investigation as a dated log, the decisions and limits, and the board validation of
version 7 with its eight findings.

## Problem

A PolarFire SoC holds five RISC-V cores and an FPGA fabric on one chip. Logic in the fabric can be a bus master: it
reads and writes DDR memory directly, as a DMA engine does. The memory protection of the processor cores does not
apply to such a master. If that logic is wrong, or is driven by software that should not have the right, it can reach
memory that belongs to something else.

The project asks what a subsystem built in the fabric can enforce on such a path, what it costs in logic, latency and
real-time behaviour, and where its protection ends. It is a research platform. It is not a production root of trust:
keys are held in ordinary fabric registers, the board has no tamper response, and there is no side-channel protection
and no certified entropy source.

## My role

I am designing and building it: the threat model, the numbered security requirements, the firewall, the mailbox and
the monitor, the integration into the fabric design, the build and the Linux-side tools. The crypto block, its formal
checks and the register-level security test framework were built in the same project by a second work stream, against
interfaces written down first.

## Design

[![The platform in the FPGA fabric: a fabric AXI4 master goes through the memory firewall before it reaches FIC0 and DDR memory; software reaches the firewall, the monitor and the mailbox over the APB bus; the crypto block is reached only through the mailbox; firewall, mailbox and crypto block report events to the monitor, which drives one security interrupt](/hsp/diagrams/architecture.svg)](/hsp/diagrams/architecture.svg)

| Block | What it does |
|---|---|
| Memory firewall | An AXI4 filter between a fabric bus master and the path to memory. Eight address-range rules with read and write permission, default deny, and deny-all after reset in the board design. A denied burst never reaches memory; the master receives an error response and the bus does not hang. An eight-entry violation log, counters, an interrupt and a lock. |
| Secure mailbox | The only way software reaches the crypto services. Each request carries a sequence number and an HMAC tag; bad length, opcode, sequence or tag is refused without side effects, and repeated authentication failures lock the mailbox. |
| Security monitor | Counts and queues events from the other blocks (denied reads and writes, replays, authentication failures, malformed requests, policy changes) and drives one security interrupt. |
| Crypto block | AES-128 and AES-256, SHA-256, HMAC-SHA256, a small key store with typed keys, zeroize and a challenge counter. It has no bus address: software never sees a key register. The AES core is the unmodified open core by secworks (BSD 2-clause); the SHA-256 core and the control logic are this project's own. |
| Test master | A programmable AXI4 master that produces bursts and measures their latency. It stands in for a DMA engine behind the firewall. |

**Changing the policy.** The firewall holds a staged and an active rule bank. A new policy is the content of an
authenticated mailbox request that also names the firewall's current generation, and the swap is atomic, including
under traffic. A request for the wrong generation is refused.

**What it does not cover.** The firewall sees only the master placed behind it. Bus masters inside the processor
subsystem, accesses by the cores themselves and a second fabric master that is not routed through it are outside its
reach, and the page will not claim otherwise.

## Results so far

### Simulation

All testbenches run in Icarus Verilog and end with 0 errors.

| Block | Checks | Notes |
|---|---|---|
| Firewall | 1325 | allow and deny per direction, bursts across a limit, 38-bit addresses, error responses, log, counters, lock, policy swap under traffic, random transactions against a software model |
| Mailbox | 1762 | sequence, tag, length and opcode checks, lockout, malformed frames, timeouts |
| Monitor | 878 | event classes, counters, queue, interrupt masking |
| System (three configurations) | 21, 5 and 32 | test master, firewall, mailbox and monitor together; the end-to-end policy change |
| Crypto block, directed tests | 5489 | error codes, key-type separation, zeroize asserted at 330 points in each of three commands |
| Crypto block behind the real mailbox | 42 requests, 183 register checks | hash, AES, HMAC, bad tag, replay, lockout, zeroize |

The crypto block was also run against published vectors: 3000 vectors per run, with and without random stalls on the
interface. They are the NIST CAVP known-answer and multi-block files for AES-128 and AES-256 in ECB and CBC mode, the
SP 800-38A examples for CTR mode, the CAVP short and long message files and the FIPS 180-4 examples for SHA-256, and
RFC 4231 cases 1 to 4, 6 and 7 for HMAC-SHA256. All match.

**Firewall latency, simulation only.** Against a modelled memory at 125 MHz, the firewall adds 2 clock cycles to a
write burst (30 to 32) and 1 to a read burst (38 to 39). For 64 bursts of 16 beats that is 2049 to 2177 cycles for
writes (+6.2 %) and 2561 to 2625 for reads (+2.5 %). The same measurement on the board is pending.

### Formal

- **Crypto block** (SymbiYosys, Z3, Yosys): the challenge counter, zeroize, the interface protocol and the absence of
  any key read-back are proven, two cover goals are reached, and a structural check finds no path from the key
  registers to any output except the two that feed the AES and SHA cores. Each of the four deliberately planted bugs
  is found.
- **Firewall policy load**: 16 properties are proven for all reachable states and 28 cover goals are reached, on the
  firewall alone, on design version 3. In the mutation run, which injects one fault per copy of the design to confirm that the properties
  catch it, 24 of 25 mutations are caught and one (M16, a limit off by one) is undecided: no counterexample and no
  proof within the time limit. The link from the mailbox to the firewall is checked in a bounded model only. This is
  not a full proof of the platform.
- **Design version 4, two build profiles.** The check that the reference decision equals the firewall's decision
  (P1c) is proven in the formal model on version 3 and on both profiles of the merged version 4 source. On the
  production profile (`BRINGUP=0`, where direct commit and staging are compiled out) all proofs pass, and 9 further
  lines do not apply, because the code they target is absent. On the bring-up profile (`BRINGUP=1`), the one
  programmed on the board, the direct check timed out, also when split by bus channel; it was then proven by a joint
  induction with six structural helper invariants, and a planted bug in the write verdict makes that task fail. The
  mutation M16 stays undecided as a proof on every version (a simulation check now covers its write-channel edge), the mailbox link is checked to a bounded depth only, and
  this page does not call the image on the board fully verified.
- **A later crypto option.** A cache of intermediate hash states, planned for a later design version, adds secret
  state. That this state cannot be read back is proven in the formal model of the crypto control block only, with an
  invariant that exists for the formal tool and is not synthesised. The option is not in the image on the board.

Detail: [what is proven, for which profile, and what is not](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/formal-verification/v01-what-is-proven-and-what-is-not/).

### Security tests

A host-side framework attacks the design through the only interface software has: 32-bit reads and writes of the four
register pages. The same tests run against the simulated design and, since design version 3, against the board. The
two are reported apart.

**Simulation** (design version 3 sources):

- 26 tests, 332 checks, none fail. Part of the tests pass by reproducing a documented limit.
- 38 of 38 negative controls are detected. A negative control is a deliberately broken copy of the design, or a
  deliberately wrong expectation, that must make the named test fail.
- Of the 22 numbered requirements, 7 are satisfied in simulation, 12 are partially satisfied and 3 are not tested by
  this framework.

**Board** (design version 3, reversible phase only):

- 26 tests: 8 pass, 2 pass and document a limit, 8 partial, 8 not tested, none fail. 174 checks held.
- The count is lower than in simulation because the board has no software reset. A test stops before any step that
  only a power cycle can undo (a lock, a zeroize, a lockout). Tests that need such a step from the start, or a
  condition the board cannot provide, such as slowing down the memory behind the firewall, did not run. "Partial"
  means the checks before that step held.
- No negative controls run on the board.

The limits are part of the result. Among them: the reset that removes the firewall lock is not authorised by anything
in the fabric; a request captured before a reset of both clock domains is accepted again after it; the violation log
holds eight entries, so later violations are counted but not logged until software drains it; keys are loaded in
clear text over the bus; lockout can be used by unauthenticated software to deny service; and software that can
write the monitor's registers can clear its counters and its queue. The full list is on
[the limits page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/decisions-and-limits/d01-decisions-and-limits/).

### Build

| Step | Result |
|---|---|
| Synthesis of the platform alone, with the crypto block | 24,934 four-input LUTs (26.8 % of the device) plus 168 for memory interfaces, 13,366 flip-flops, 14 small RAM blocks, no DSP block. Estimated timing met at 125 MHz and 50 MHz; a synthesis estimate. |
| Synthesis of the platform alone, without the crypto block | 8,166 LUTs, 4,398 flip-flops, 14 small RAM blocks |
| Place and route of the complete fabric design (the reference design, the acquisition blocks of the [stream acquisition project](/projects/fpga-soc/microchip-polarfire-soc/pfdaq/) and the platform) | Timing met in all four multi-corner checks, setup and hold. Figures for design version 3: 50,788 of 93,516 four-input LUTs (54.3 %), 29,426 flip-flops, worst setup slack 0.299 ns. The programming file was written to the board over JTAG and verified. |

### Board

**The platform on the board.** Design versions 3 and then 4 were programmed over JTAG, with the previous fabric image
kept as the way back. Programming version 4 halts the board, so it needed one physical power cycle; afterwards the
boot identifier had changed, the SD card image hash was unchanged, and the firewall reported its version 4 register.
The reversible phase of the security tests is reported above and gave the same counts on both versions. The 27
functional tests of the [stream acquisition project](/projects/fpga-soc/microchip-polarfire-soc/pfdaq/) were repeated
with the platform in the fabric: 27 of 27 pass on version 4 too.

**Version 5 on the board.** After the power cycle the firewall reports its version 5 register and the counters read zero.
The 27 functional tests pass as on version 4 (13 measurements, two known issues). The board security tests, reversible
phase, give 26 tests, 8 pass, 2 document a limit, 8 partial, 8 not tested, none fail, 176 checks (version 4: 174 checks).
The firewall overhead, five repetitions, is the same as below: enabled and disabled give identical cycle counts for writes
(9,386) and about 13,100 for reads. The remoteproc test leaves the fourth core stopped by design, as on version 4, and a warm
reboot restores it.

**Version 7 on the board.** Programmed on 9 December and verified; the board halted and needed one physical power
cycle. The 27 functional tests pass on a rerun, and the reversible phase of the security tests gives 26 tests, 8 pass, 2
document a limit, 8 partial, 8 not tested, none fail, 176 checks. The adversarial pass is on
[its own page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/board-validation-dv7/b01-board-validation-of-dv7/), with the property table (3 of 19 requirements satisfied on the board,
15 partial, 1 not tested) and
[the eight findings](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/board-validation-dv7/b02-findings-of-the-adversarial-pass/) with a rating each.

**Firewall overhead on the board.** Design version 4, 125 MHz fabric clock, five repetitions per cell. "On" is the
firewall enabled with one allow rule; "off" is its enable bit cleared. The firewall is still in the data path when it
is off, so this is not a comparison with a design that has no firewall. Cycles are for the whole run of the test
master; the table gives the range over the five repetitions. No bus error occurred.

| Direction | Bursts × beats | Off, cycles | On, cycles |
|---|---|---|---|
| Read | 256 × 16 | 13,109 to 13,287 | 13,131 to 13,260 |
| Read | 64 × 64 | 6,356 to 6,467 | 6,351 to 6,448 |
| Write | 256 × 16 | 9,386 to 9,387 | 9,386 to 9,387 |
| Write | 64 × 64 | 5,436 to 5,439 | 5,437 to 5,441 |

The ranges overlap in every cell, so no difference is measurable here. That is not a contradiction of the 2 and 1
cycle figures from simulation: those are per burst, the board run is dominated by memory latency, and read runs
vary by about 1 % from one repetition to the next. A first pass of this measurement was invalid, because the allow rule
had not been committed; it was discarded and repeated.

Record: [the summary](/hsp/evidence/fw-overhead-dv4-summary.txt) (board). Method:
[how each number was measured](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/method/m01-how-each-number-was-measured/).

### Real-time behaviour on the board

The fourth U54 core runs a small real-time firmware beside Linux, in a separate image on the SD card. This is the
state of the measurements, not a result.

- **Message storm.** The supervisor answered 300 of 300 requests in the gate run.
- **Idle period jitter.** A 1 ms timer on that core, 2,000 samples per run, timer resolution 1.67 ns. Over three
  sessions, 6 of 9 idle runs gave a result: the largest deviation per run lies between 1.01 µs and 3.59 µs. These are
  preliminary: the spread between runs is large, three runs produced no result, and six runs are not a worst case.
- **Jitter under load and interrupt latency.** No valid figure. No interrupt-latency run recorded a sample. Under
  Linux load the real-time agent stops answering: with the first firmware the three load runs of one session finished,
  but in each one activation came about one whole period late, and after a change that removed the per-message
  console output none finished. It
  stops mainly when Linux is active on the fabric bus and rarely when idle, which points to a timing-dependent race;
  a review of the interrupt path found no nesting error, and the cause is open. The idle figure above is the only
  jitter result. No latency, jitter-under-load or worst-case execution time is stated on this page; an observed
  maximum is not a bound.

Detail: [the investigation as a dated log](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/real-time-investigation/r01-the-agent-that-stops-under-linux-load/).

**Crypto through the mailbox against software.** Measured on design version 2. A C loop on Linux sends authenticated
requests through the mailbox; one request frame carries at most 64 bytes of data, and every answer was checked against
a software reference. The software figure is OpenSSL on one U54 core at 64-byte blocks, from the baseline below.

| Algorithm | Fabric, through the mailbox | Software, one U54 core |
|---|---|---|
| SHA-256, 64 bytes per request | 3.9 MB/s | 3.1 MB/s |
| AES-128-CBC, 32 bytes per request | 1.75 MB/s | 8.9 MB/s |

The fabric path is slower than software for AES, by about five times. It is also compared here at its best point: at
16,384-byte blocks the same core hashes at 7.6 MB/s in software, about twice the mailbox figure. The cost is the
64-byte frame and the tag check on every request, not the cores. The block isolates keys from software; it is not an
accelerator.

**Crypto through the mailbox on design version 4 (8 December).** A new method, because the first one paid the 1.3 µs
timer read twice per request. One clock pair now covers a batch of 1,000 requests, repeated three times per cell; the
table gives the mean per request and the 95 % interval over the three. Only the public built-in test key was used, every
answer was checked against Python's hashlib or OpenSSL, the mailbox failure counter stayed 0, and the board was left as
it was found. These are observations on one board, not bounds.

| Request | Bytes | µs per request | ±95 % |
|---|---|---|---|
| Ping, no crypto | 0 | 4.44 | 0.08 |
| Status, authenticated | 0 | 9.21 | 0.10 |
| SHA-256, one shot | 64 | 18.87 | 0.17 |
| SHA-256, streamed | 64 | 15.27 | 0.04 |
| HMAC-SHA256, streamed | 64 | 15.26 | 0.04 |
| HMAC-SHA256, one shot | 60 | 23.69 | 0.12 |
| AES-128-CBC encrypt | 32 | 17.29 | 0.39 |
| AES-128-ECB encrypt | 48 | 19.49 | 0.37 |
| AES-256-CBC encrypt | 32 | 18.13 | 0.24 |
| AES-256-ECB encrypt | 48 | 20.74 | 0.04 |

A request takes 26 to 113 register accesses on the bus. My first reading of this table, that those accesses are 85 to
90 % of the time, was wrong: it multiplied the access count by the cost of one isolated back-to-back access. The
version 5 run below shows that the tag check was about half of a request on version 4. The probes that would time the
tag check alone are not in either design version, so the split is inferred from the difference between the two versions and is
not read from a counter.

SHA-256 over 1, 4, 16 and 64 KiB in 64-byte frames runs at 3.98, 4.26, 4.21 and 4.18 MB/s, flat, while OpenSSL on one
U54 core gives 7.0 to 7.5 MB/s. There is no AES sweep, because an AES request holds at most 48 bytes. The client
processor time in the raw file comes from a 10 ms tick and is too coarse to quote.
Record: [summary and cells](/hsp/evidence/d7-dv4-summary.md) (board).

**The same benchmark on design version 5 (8 December).** Same code, same command, same board, after the power cycle:
1,000 requests, three repetitions, 34,115 requests in all, every answer verified, no failure counted. Version 5 keeps the
two intermediate hash states of the last tag key and runs the hash core two rounds per clock.

| Request | v4 µs | v5 µs | Change |
|---|---|---|---|
| Ping, no crypto | 4.44 | 4.42 | 0 % |
| Status, authenticated | 9.21 | 4.53 | −51 % |
| SHA-256, one shot | 18.87 | 12.36 | −34 % |
| SHA-256, streamed | 15.27 | 9.28 | −39 % |
| HMAC-SHA256, streamed | 15.26 | 9.30 | −39 % |
| HMAC-SHA256, one shot | 23.69 | 15.30 | −35 % |
| AES-128-CBC encrypt | 17.29 | 12.13 | −30 % |
| AES-128-ECB encrypt | 19.49 | 14.17 | −27 % |
| AES-256-CBC encrypt | 18.13 | 13.03 | −28 % |
| AES-256-ECB encrypt | 20.74 | 15.45 | −26 % |

The ping, which has no tag check, does not change. Every request that carries a tag is 4.7 to 6.5 µs cheaper, so on
version 4 the tag check cost about 4.7 µs per request and on version 5 it is close to zero. The streamed SHA-256 reaches
about 7.0 MB/s for 1 to 64 KiB, level with OpenSSL on one U54 core (7.0 to 7.6 MB/s), where version 4 gave 4.0 to 4.3. These
are observations on one board. The cache of hash states in version 5 is proven not to be readable back in the formal model only,
and the design is not fully verified (see Formal).
Record: [summary and cells](/hsp/evidence/d7-dv5-summary.md) (board).

**Software baseline.** OpenSSL 3.2.6 `speed` on one U54 core under Linux 6.18, single thread, two seconds per cell,
board otherwise idle. This is the figure the fabric crypto block is compared with.

[![OpenSSL speed on one U54 core, software only, in megabytes per second against block size; the values are in the table below](/hsp/diagrams/sw-baseline-u54.svg)](/hsp/diagrams/sw-baseline-u54.svg)

| Algorithm | 16-byte blocks | 64-byte blocks | 16,384-byte blocks |
|---|---|---|---|
| AES-128-CBC | 7.3 MB/s | 8.9 MB/s | 9.6 MB/s |
| AES-256-CBC | 5.7 MB/s | 6.6 MB/s | 7.0 MB/s |
| SHA-256 | 1.3 MB/s | 3.1 MB/s | 7.6 MB/s |
| HMAC-SHA256 | 0.7 MB/s | 2.0 MB/s | 7.5 MB/s |

Record: [all block sizes](/hsp/evidence/sw_u54.csv) (board).

**The chip's own bus protection.** The processor subsystem has a memory protection unit for each bus master, including
the three fabric interfaces: 16 regions each, power-of-two sizes only, and one record of the last failing access. A
read-only probe running in machine mode on the fourth U54 core read those registers on the board. For the first two
fabric interfaces all 16 regions allow read, write and execute over the whole address space with no lock bit; for the
third, 8 regions do. No failure was recorded. On this board, as the reference design configures it, the protection
unit restricts nothing for fabric masters. That is a configuration, not a defect, and the unit can be configured more
tightly. The probe wrote nothing, and the board passed its 27 functional tests afterwards with its normal image.

Record: [probe output](/hsp/evidence/mpu_probe_fic.txt) (board).

This is why the comparison in the project has three cases: no protection, the chip's own unit configured for the same
policy, and the fabric firewall. The first has been observed, and the fabric firewall now runs on the board. The
chip's own unit has not been configured for the same policy, and the measured comparison of the three is pending.

## Pending

- The 8 security tests that need a power cycle to undo
- A second fabric master against a denied window (the test was inconclusive), and a burst that crosses a 4 KiB boundary out of an allowed rule
- The four findings rated to be fixed: no design change has been made for them
- The crypto comparison repeated on the current design version
- The chip's own protection unit configured and measured for the same policy
- Interrupt latency and jitter under load on the fourth U54 core: no valid figure, and the agent stopping under Linux
  load is unexplained. Worst-case execution time would need analysis, not only measurement
- Idle jitter repeated until the runs agree
- The firewall overhead repeated with a design that has no firewall in the path
- A proof for the mutation M16 (a simulation check covers its write-channel edge) and a full model of the mailbox link
- Board results for a later design version
- Measured boot and attestation experiments, reversible ones only

No video or board photograph exists for this project yet.

## Safety rules for the board

Every action on the board is reversible. No fuse is programmed, the debug port is not disabled, the device is not
locked, and the boot configuration is changed only with a verified way back. Only test keys are used.
