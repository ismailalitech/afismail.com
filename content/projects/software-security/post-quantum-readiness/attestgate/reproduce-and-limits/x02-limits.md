+++
title = "Limits and what is not claimed"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The limits of the evidence, in one list."
weight = 20
+++

## Limits

- **Not independent in every sense.** The signature check is a stock library on an unmerged branch. The claims logic is
  ours and decides 18 of the 39 attacks in the 45 cases. The owner's checker is the author's own.
- **No appraisal by Veraison.** It cannot verify ML-DSA until the library change lands, and a scheme would be needed.
- **Encodings differ, partly.** The STM32H573 and the fabric root emit COSE evidence that the stock library and our
  claims check accept (12 of 12 and 10 of 10 live tokens, 18 of 18 attacks rejected on each). The RW612 and the Zynq
  UltraScale+ still answer only the older line protocol, so the encoding gap is open for them. Gate 1 attacks COSE
  tokens from synthetic packs.
- **Claims are checked only by our own logic.** For the live COSE tokens 4 of 18 attacks on each board are rejected
  only there. No independent party validates the claims.
- **Anyone can forge the STM32 inner token.** The nested PSA token is signed with TF-M's published development
  attestation key, the same on every board, so anyone can forge it. Its boot seed is a constant. Only the ML-DSA-65
  signature ties the evidence to this chip. The nested checks show that our logic parses and checks the token, not that
  it is authentic. The earlier [Aegis page on the STM32](/projects/fpga-soc/microchip-polarfire-soc/aegis/attesting-an-endpoint/a04-attest-the-stm32/) gives the detail.
- **The Zynq UltraScale+ key binding is not checked.** Its key is stable and its six boot measurements match the boot
  image, but how the key is bound to the chip was not tested in this project. It measures no programmable logic,
  kernel or root file system.
- **The PolarFire SoC is not a root here.** It was the gateway of the earlier project with a software key and signs
  no evidence in AttestGate. The signer is simulated and builds into the full design on the PC, but it is not on the
  board. Its secret would be a constant in the bitstream, with JTAG and the programming file outside the boundary.
  Its signing time is an estimate.
- **Synthetic vectors.** The re-signing attacks use a public test seed. They test claims logic, not a device.
- **The firmware reports its own measurement.** On the STM32 it is the bootloader's record, not proof of the running
  code.
- **The RW612 measures itself.** No secure boot, so modified firmware could report the good hash. Not tested. The
  reference value in the earlier release did not match the flash image in its first 1 KB.
- **The fabric secret is a development constant.** Variant A is measured boot with key binding. It does not resist
  anyone with the bitstream, a flash dump or JTAG, a modified bitstream, fault injection or side channels.
- **Timing, one core.** In-order, no caches, internal block RAM, one compiler output, one bitstream. Variant C ran at
  100 MHz although its build missed setup timing by 35 ps. A pass is evidence at 2800 signatures, not a proof. The
  classes are coarse and the planted leak is synthetic.
- **No power or electromagnetic test.** A timing gate says nothing about them.
- **One STM32 board of three.** Only one of the three STM32H573 boards on the bench could be used.
- **The STM32 timing result is core-level only.** It ran from SRAM with TF-M halted. The deployed secure image, with
  flash wait states, the instruction cache and TF-M's library copies, was not timed. A planted table lookup was not
  detected, as expected from SRAM, which the instruction cache (on during the runs) does not cover, and the A/A runs on the branch build were underpowered.
- **The CI gates read stored evidence.** They re-run the acceptance of the stored live tokens, the attack cases and the
  soft-core timing result. They do not re-run the STM32 timing check, the 17 RW612 and 20 Zynq UltraScale+ offline
  cases (the acceptance gate uses 4 of 4 stored quotes of each), the PolarFire work or anything live. They run by hand
  on one PC, not in a hosted pipeline, and they do not show that a board is secure today. The evidence bundle is not published.
- **Statements about other people's work** come from abstracts, papers or READMEs read on 20 December 2026 and may
  change.

## Not claimed

- The first post-quantum attestation on a microcontroller or an FPGA, the first attack matrix, a new timing method.
- That ML-DSA signing is constant-time, or that the stock build is side-channel secure.
- A protected or tamper-resistant key, secure boot, or equivalence to a silicon root of trust.
- That a stock verifier appraises the evidence, or authorship of the go-cose pull request.
- Anything about a PolarFire root of trust: the signer in its fabric is simulated and built on a PC, not on the board.
- A timing result for TF-M's secure partition, the deployed STM32 image or any other Cortex-M: not measured.
- Any result of the earlier Aegis project as an AttestGate result.
