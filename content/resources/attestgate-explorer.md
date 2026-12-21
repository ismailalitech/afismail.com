+++
title = "AttestGate architecture explorer"
description = "Every component and connection of AttestGate: select a block or a line, or play five walks step by step, each step labelled with where its claim comes from."
draft = true
weight = 78

[params]
  topics = ["Tool"]
  toc = true
+++

An interactive map of [AttestGate](/projects/software-security/post-quantum-readiness/attestgate/), a chain that
combines post-quantum attestation on two hardware roots of trust, a verifier built on a stock signature library and
two gates, as documented on 21 December 2026. Select a box to see what it does and how far it has been checked.
Select a line to see what it carries. Five walks play one case at a time. It runs in the browser and sends nothing.

**[Open the explorer](/attestgate/explorer/)**

## What the labels mean

| Label | Meaning |
|---|---|
| L, live on hardware | Run on a real board; the log or report is kept. |
| V, vectors or offline check | Run on saved or synthetic tokens on the host; no board in the loop. |
| S, simulation | Checked in simulation of the real source. |
| D, design intent | Planned; not built. |
| P, pending | No result yet. |

Everything on the map comes from one file, [`architecture.yaml`](/attestgate/architecture.yaml). The build stops if a
step has no label or a link points at a page that does not exist.
