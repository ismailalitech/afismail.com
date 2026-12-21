+++
title = "Limits and what is not claimed"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "The limits of the evidence, in one list."
weight = 20
+++

## Limits

- **Not independent in every sense.** The signature check is a stock library on an unmerged branch. The claims logic is
  ours and decides 18 of the 45 attack cases. The owner's checker is the author's own.
- **No appraisal by Veraison.** It cannot verify ML-DSA until the library change lands, and a scheme would be needed.
- **Encodings differ, partly.** The fabric root now emits COSE evidence that the stock library and our claims check
  accept (10 of 10 live tokens, 18 of 18 attacks rejected). The RW612 still answers only the older line protocol, so
  the encoding gap is open for it. Gate 1 attacks COSE tokens from synthetic packs.
- **Claims are checked only by our own logic.** For the live COSE tokens 4 of 18 attacks are rejected only there; no
  independent party validates the claims.
- **Synthetic vectors.** The re-signing attacks use a public test seed. They test claims logic, not a device.
- **The RW612 measures itself.** No secure boot, so modified firmware could report the good hash; not tested. The
  reference value in the earlier release did not match the flash image in its first 1 KB.
- **The fabric secret is a development constant.** Variant A is measured boot with key binding. It does not resist
  anyone with the bitstream, a flash dump or JTAG, a modified bitstream, fault injection or side channels.
- **Timing, one core.** In-order, no caches, internal block RAM, one compiler output, one bitstream. Variant C ran at
  100 MHz although its build missed setup timing by 35 ps. A pass is evidence at 2800 signatures, not a proof. The
  classes are coarse and the planted leak is synthetic.
- **No power or electromagnetic test.** A timing gate says nothing about them.
- **One STM32 board could not be used.**
- **Statements about other people's work** come from abstracts, papers or READMEs read on 20 December 2026 and may
  change.

## Not claimed

- The first post-quantum attestation on a microcontroller or an FPGA, the first attack matrix, a new timing method.
- That ML-DSA signing is constant-time, or that the stock build is side-channel secure.
- A protected or tamper-resistant key, secure boot, or equivalence to a silicon root of trust.
- That a stock verifier appraises the evidence, or authorship of the go-cose pull request.
- Anything about a PolarFire root of trust or an STM32 prover: not built.
- Any result of the earlier Aegis project as an AttestGate result.
