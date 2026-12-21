+++
title = "Roadmap"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "What would raise the evidence level, in the order that matters, with the label each item has today."
weight = 30
+++

| Next step | Why | Label today |
|---|---|---|
| A timing test inside the STM32 secure partition: a timing image in the secure slot, with the same pre-registration and planted branch | The core-level check from SRAM is done. The deployed image with flash wait states, the cache and TF-M's library copies is not | P |
| Run the CI gates in a hosted pipeline on every change, and add the STM32 timing check to the timing gate | The five gates and the bundle exist and pass, but run by hand on one PC | P |
| A signer inside the PolarFire fabric, on silicon | The signer is simulated on its RTL and builds next to the security platform with timing met (68.00 % of the 4LUT). Next: run the full prover on the RTL, then program the kit after a separate decision, with the rollback files restored and checked | D |
| Produce COSE evidence from the RW612 and the Zynq UltraScale+ and run it through the same live check | Done for the STM32H573 and the fabric core. Open for these two, which answer the older format only | P |
| Appraise through Veraison once the ML-DSA library change merges, with a custom profile | Turns the stock signature library into stock appraisal | P |
| A real device-unique secret for the soft core | Removes the public development constant | D |
| Check how the Zynq UltraScale+ key is bound to the chip | The live run shows a stable key, not its protection | P |
| Run variant B live | Completes the variant set | P |
| Follow the go-cose pull requests | The review is posted, the branch was re-tested, and the conformance vectors are open as pull request 238. The next step depends on the maintainers | V |
