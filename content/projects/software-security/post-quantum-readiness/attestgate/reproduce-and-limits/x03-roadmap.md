+++
title = "Roadmap"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "What would raise the evidence level, in the order that matters, with the label each item has today."
weight = 30
+++

| Next step | Why | Label today |
|---|---|---|
| Produce COSE evidence from the RW612 and run it through the same live check | Done for the fabric core (10 of 10 tokens, 18 of 18 attacks); open for the RW612, which answers the legacy format only | P |
| Appraise through Veraison once the ML-DSA library change merges, with a custom profile | Turns the stock signature library into stock appraisal | P |
| Wire both gates into a release pipeline with the negative controls (SecureBench) | The gates run by hand today | P |
| A signer inside the PolarFire fabric | A second hardware-bound root instead of a software key | D |
| An STM32 TF-M prover and a cycle-count test in its secure partition | A third root and a Cortex-M timing result | D |
| A real device-unique secret for the soft core | Removes the public development constant | D |
| Run variant B live | Completes the variant set | P |
| Review and test vectors for the go-cose pull request | The only candidate for an independent contribution; nothing has been sent | D |

Nothing is sent to anyone without the owner's decision.
