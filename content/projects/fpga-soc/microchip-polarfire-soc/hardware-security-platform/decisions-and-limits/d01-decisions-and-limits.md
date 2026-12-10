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

*State.* The production profile passes its formal checks and has not been built. The image on the board is the
bring-up profile, so this weakness is present on the board.

### Counters wide enough to measure with

The generation and the mailbox sequence number are 16 bits. A request for an old generation, or a sequence number
that is not above the last one, is a replay and is refused, so the counters cannot wrap; they run out. Version 5
widens the generation to 32 bits.

*Rejected.* A wrap-around comparison: old requests would become valid again after 65,536 requests.

*State.* The sequence number is still 16 bits in version 5.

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
