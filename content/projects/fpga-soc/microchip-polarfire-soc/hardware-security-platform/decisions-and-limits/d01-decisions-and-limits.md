+++
title = "The decisions, and what the platform does not protect"
date = '2026-12-08T00:00:00+01:00'
draft = false
description = "The design decisions of the platform with the reason for each and what was rejected, then the list of its limits: what it cannot see, what software can still do, what is weak about its keys, and where the evidence stops."
weight = 10

[params]
+++

The first half of this page is the decisions that shaped the platform, each with its reason. The second half is the
list of what it does not protect. Most entries of that list are reproduced by a test, and those say which one. The
state is that of 10 December 2026.

## Decisions

### One question, three cases

The project compares three ways of limiting a fabric bus master: no protection, the chip's own protection unit
configured for a policy, and a firewall in the fabric. The question that separates them is how a policy is changed
while traffic runs. So the firewall holds two rule banks and swaps them atomically on an authenticated request.

*State.* The first case was observed and the firewall runs on the board. The chip's own unit has not been configured:
the first plan left out all writes to it, a later decision allows volatile writes to one region from the fourth core,
never its lock bit, and that has not been done.

### The policy travels inside the authenticated request

The first design staged the rules through the register bus and authorised the swap with a checksum over them. The
security tests and the formal checks found weaknesses in that before anything was on the board. Now the rules are the
payload of the mailbox request, the tag covers them, the request names the firewall's current generation, and the
firewall denies everything after reset in the board design.

*Rejected.* Keeping an unkeyed checksum as the binding between request and rules.

### The crypto block has no bus address

Software reaches it only through the mailbox, and every request carries a tag. No key register can be addressed. The
price is speed: every 64 bytes of data cost a frame and a tag check, which is why AES through the mailbox is about
five times slower than software on the same chip.

*Rejected.* A session mode with one tag followed by unauthenticated data frames: software with access to the
registers could inject frames into an open session. A wider mailbox or more words per frame: the register bus is the
limit, not the frame.

### The firewall sits on its own port

The firewall's output goes to a second master port of the memory interconnect. The acquisition path of the
[stream acquisition project](/projects/fpga-soc/microchip-polarfire-soc/pfdaq/) is not routed through it and is
unchanged. That kept the way back simple and the 27 functional tests meaningful. It also means the firewall protects
only the master behind it, which is the first limit below.

### A production profile as a build parameter

On versions 2 and 3, software can switch the firewall off or install a policy directly after every reset, until
software sets a lock. A warm reboot is a reset. So the authenticated load could be walked around without forging
anything. Version 4 has a build parameter that removes those paths.

*Rejected.* A run-time "production" bit: that is what the lock already is, and it has the same weakness. Removing the
bring-up paths altogether: the measurements need them.

*State.* The production profile passes its formal checks and is now built: it is the image on the board. That
removes the walk-around above, but not the weakness it was meant to fix in general - see the next finding, which a
later reboot test on that same board image reproduced directly.

### A reboot undoes the production profile's own protection

The production profile keeps every key in the same plain fabric registers as the bring-up profile - nothing about
it is non-volatile. A reboot test on the board, after the production profile was built and programmed, found
exactly what that implies: the key behind the mailbox's authenticated requests resets to the project's own public
test key on every reset, and root can commit an authenticated policy with it before any real key is loaded again.
The production profile protects authenticated requests only strictly after a real key has already been loaded in
the current boot - it is not a claim that the board is protected once booted, and nothing on this site should be
read to say otherwise.

A boot-firmware hook that loads a real key as early as possible narrows the window, but does not close it: whoever
reaches the mailbox before that hook runs still wins, and on this board's own reference configuration (the
processor subsystem's own protection unit configured wide open, root able to read raw physical memory) a key
available to an early boot hook is no safer at rest than the key it replaces. A real fix needs a key, or key
material, that survives a reset without being readable the same way - not attempted this version, and bounded by
the same reversible-only rule as every other decision here: no one-time fuse, no permanent lock bit on the non-volatile
memory that would hold it, no debug-port change. What is still open within that bound: non-volatile storage used
without its own permanent-lock mode, a key wrapped under something the fabric already holds, or a secure store
outside the fabric entirely, if this platform turns out to have one.

*Rejected.* Loading the key from boot firmware without saying this is a race and not a fix: the project's own
documents say so because the earlier wording ("a production profile as a build parameter") was read, correctly,
as implying more protection than a build parameter alone gives once a board can simply be turned off and on.

### Counters wide enough to measure with

The generation and the mailbox sequence number are 16 bits. A request for an old generation, or a sequence number
that is not above the last one, is a replay and is refused, so the counters cannot wrap; they run out. Version 5
widens the generation to 32 bits, merged into the main line in version 8.

*Rejected.* A wrap-around comparison: old requests would become valid again after 65,536 requests.

*State.* The sequence number is still 16 bits in version 8. Instead of widening it, version 8 bounds the check to a
forward window of 1024 and adds an authenticated reseed opcode to recover without exhausting the whole space -
two crafted requests used to be enough to use it up; that is fixed, in simulation and formal, and confirmed on the
board (version 8b): a jump to the top of the space is refused, and the authenticated reseed recovers it inside
its own recovery zone, refused outside it.

### Version 8: bound the window instead of widening it, and three fixes that followed from the adversarial pass

Six fixes went into version 8, ordered by findings from the version 7 adversarial pass: the sequence window above;
`LOCK_N` and a repeated-`UNLOCK` cooldown now both need the authenticated opcode that owns them, not a bare
register write; the monitor's own event counters and dropped-event count lost their software clear path outright,
a reset is the only way now; the software-report class that could zeroize the keys with one unauthenticated write
now goes through the same tag check as a policy commit. All six pass in simulation and (except the software-report
fix, out of scope for that formal pass) in formal checks, and all six were then run on the board (version 8b):
the sequence window, `LOCK_N` and the `UNLOCK` cooldown and the monitor's own counters all held up exactly as the
RTL/formal work predicted; the software-report fix held too, but checking it directly against the RTL found that
the lockdown mask it is gated by is itself still unauthenticated - the next finding below.

*Rejected.* Fixing the sequence space by widening it to match the generation: it would cost a wider frame format and
a new formal proof for a fix the bounded-window approach gives more cheaply.

### What checking the fixes found: three more findings

Checking these fixes against the RTL directly, rather than assuming the fix closes what it targets, found three
things the earlier pass had not:

- The sequence window answers before the tag check runs. A caller with no key can send a frame with a wrong tag and
  learn, from the error code alone - sequence error against a crypto cycle that actually ran - whether a chosen
  sequence number is inside the live window. About 16 such frames locate the last accepted one by bisection. This
  does not forge anything by itself; it hands away one secret an attacker with a key did not have before.
  Accepted as a documented limit this version, not fixed: closing it means paying the tag-check cost on every
  frame, which the original fix was trying to avoid.
- The monitor's own lockdown mask - which event classes zeroize the keys and lock the mailbox - is unauthenticated
  on its own, the same way `LOCK_N` was before version 8 fixed that: a plain register write still changes it, and
  this block has no production-profile parameter at all to close that in a build the way the firewall has one.
  Reproduced directly: an unauthenticated write cleared the mask again right after a test that depended on it.
  Mitigated, not fixed - boot firmware can lock this block early, narrowing the window, which is the subject of
  the measured-boot work below, but a later-booting attacker still wins if it runs first.
- The production profile does not survive a reboot. See the next section; it is the most consequential of the
  three.

### A cheaper tag check

Most of the time a request spends in the fabric is the tag check. Two changes shorten it: keeping the two
intermediate hash states of the tag key, and two hash rounds per clock. Both are parameters, off in version 4 and on
in version 5.

*Rejected.* A faster AES core: AES is the smaller part of a request, and the register bus caps the result anyway.

### What I did not change to save area

Sharing the address comparators between the read and the write channel would save about half of them. It would
serialise two addresses that arrive together and invalidate the proofs P1 to P3. An AES core that only encrypts would
save area and remove decryption. Neither was applied; the design uses 54 % of the device and meets timing.

### One timing exception, written down

The policy word crosses from the mailbox clock to the firewall clock while the mailbox holds it still. The timing tool
flagged that path in the first build of version 3. It has a 12 ns bound in a constraint file with the reasoning in the
file. This crossing is not in any formal model.

### Every board action is reversible

No fuse, no lock bit of the device, no change to the debug port, no write to the non-volatile boot memory. Each
fabric image is programmed with the previous one kept, and each change of the SD card is made with a verified image to
put back. Only test keys are used. This rule is also why eight security tests have not run on the board: they need a
step that only a power cycle undoes.

## What the platform does not protect

### What the firewall cannot see

- Bus masters inside the processor subsystem, and the processor cores themselves. On version 7 a transfer by the
  subsystem's own DMA wrote into a window the firewall denies to the fabric master and no counter moved.
- A burst that starts inside an allowed rule and crosses a 4 KiB boundary into a denied area was not caught on the
  board; that test is marked inconclusive.
- A fabric bus master that is not routed through it. On the board that includes the acquisition path named above.
- On this board, as the reference design configures it, the chip's own protection unit restricts nothing for the
  fabric interfaces ([probe output](/hsp/evidence/mpu_probe_fic.txt)). Nothing else stands behind the firewall.
- Code in machine mode, and whoever writes the fabric image, are trusted. So is the boot chain on the SD card, which
  Linux can write.

### What software with access to the registers can still do

- **Switch the firewall off, or install any policy, after a reset.** On the image that is on the board, until
  software sets the lock. Security tests ST-FW-04 and ST-POL-02 reproduce it in simulation.
- **Remove the lock by a reset.** The reset that clears the lock is not authorised by anything in the fabric.
- **Replay after a reset.** A request captured before a reset of both clock domains is accepted again after it. The
  sequence counter and the generation start again at the same values.
- **Deny service.** Repeated requests with a bad tag lock the mailbox, and that needs no key. A zeroize leaves the
  crypto block unusable until a reset.
- **Erase the record.** The firewall's violation log holds eight entries; later violations are counted, not logged,
  until software drains it. The monitor's queue keeps the oldest entries, and its counters, pending bits and queue can
  be cleared by anyone who can write its registers.
- **Raise a false event.** The monitor's software-report class is unauthenticated.
- **Use up the counters.** 65,535 policy loads or mailbox requests, then only a reset continues. On the board, two
  authenticated requests that name the sequence numbers 0xFFFE and 0xFFFF are enough, because only an increase is
  checked.
- **Stop the mailbox with one write.** With the software-report class in the monitor's lockdown mask, one
  unauthenticated write put the mailbox into lockdown on version 7, and every request failed until a power cycle.
- **Lower the lockout threshold.** `LOCK_N` is not authenticated.

These and the other findings of the adversarial pass, with a rating each, are on
[the findings page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/board-validation-dv7/b02-findings-of-the-adversarial-pass/). Items still undecided: the mutation M16 and the write
channel of P1c on version 5 are not proven, and I have not decided whether to change the design for the findings
rated to be fixed.

### Rules

- Allow rules only, by address range, with read and write permission. A burst that spans two adjacent rules is denied.
- Eight rules in the firewall; an authenticated request carries five, and disables the other three.
- One transaction in flight per direction.

### Keys

- Keys are held in ordinary fabric registers. Nothing detects tampering, and nothing protects against timing or power
  side channels or fault injection.
- Keys are loaded in clear text over the register bus. Software that loads a key has seen it.
- The key in slot 0 is a test key that is built into the design and public. Whoever holds the mailbox key can
  authorise a policy; in this setup that is any software that knows the test key.
- **A reboot returns slot 0 to that public test key, even on the production profile.** See the reboot finding
  above; a reboot is not a special case here, it is the ordinary case this project has to assume for a key that
  lives only in fabric registers.
- No certified entropy source, and no value that is fresh per boot.

### Speed and time

- The crypto block isolates keys. It is not an accelerator: AES through the mailbox is slower than software.
- No real-time guarantee of any kind. Interrupt latency on the supervisor core is not measured, and the measurement
  agent stops under Linux load for a reason I have not found
  ([log](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/real-time-investigation/r01-the-agent-that-stops-under-linux-load/)).

### Where the evidence stops

- For the image on the board, the proof that the firewall's decision equals the reference decision needed a joint
  induction with six helper invariants, because the direct check timed out. One planted bug, a limit one byte too wide, is undecided on every version and not covered by simulation
  ([formal page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/formal-verification/v01-what-is-proven-and-what-is-not/)).
- The link from mailbox to firewall is checked to a bounded depth only, and its clock crossing is not modelled.
- The proofs are on the Verilog source. The placed design is not checked against it.
- The AES, SHA-256 and HMAC results rest on published test vectors in simulation, not on proof.
- On the board, 8 of 26 security tests have not run and 8 ran in part. No negative control runs on the board.
- One board, on a bench, for hours. No statement about other units, temperature, voltage or ageing.
- No measured boot and no attestation exist yet. Nothing on the board is anchored in fuses or in the device's own
  security services, by the rule above.

## What it is, then

A research platform that shows what a subsystem in the fabric can enforce on one bus master, with the evidence for
each property labelled by where it comes from. It is not a production root of trust.
