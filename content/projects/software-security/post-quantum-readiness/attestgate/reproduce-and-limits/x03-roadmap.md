+++
title = "Roadmap"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "What would raise the evidence level, in the order that matters, with the label each item has today."
weight = 30
+++

| Next step | Why | Label today |
|---|---|---|
| A cycle-count timing test inside the STM32 secure partition, with the same pre-registration and planted leak | Applies gate 2 to a Cortex-M33 under TF-M, where the method's prior art comes from | P |
| Wire both gates into a release pipeline with the negative controls, and publish an evidence bundle per release | The gates run by hand today | P |
| A signer inside the PolarFire fabric | Makes the PolarFire SoC a hardware root instead of a gateway with a software key | D |
| Produce COSE evidence from the RW612 and the Zynq UltraScale+ and run it through the same live check | Done for the STM32H573 and the fabric core. Open for these two, which answer the older format only | P |
| Appraise through Veraison once the ML-DSA library change merges, with a custom profile | Turns the stock signature library into stock appraisal | P |
| A real device-unique secret for the soft core | Removes the public development constant | D |
| Check how the Zynq UltraScale+ key is bound to the chip | The live run shows a stable key, not its protection | P |
| Run variant B live | Completes the variant set | P |
| Follow the go-cose pull request | The review with tests and a suggested fix is posted. The next step depends on the maintainers | V |
