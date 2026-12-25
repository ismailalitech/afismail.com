+++
title = "AttestGate architecture explorer"
description = "Every component and connection of AttestGate: select a block or a line, or play nine walks step by step, each labelled with where its claim comes from: live on hardware, vectors, simulation, design intent or pending."
url = "/attestgate/explorer/"
layout = "explorer"

[params]
  data = "attestgate/architecture.yaml"
  base = "/projects/software-security/post-quantum-readiness/attestgate/"
  about = "/resources/attestgate-explorer/"
  intro = """Post-quantum remote attestation from four live boards, checked by two gates, as documented on {date}. Select a component or a connection, or play a walk step by step. Every component, connection and step carries a label that says where the claim comes from: live on hardware, vectors or an offline check, simulation, design intent, or pending. The claim of the project is the combination of its parts. No single part is new."""
  source = """written from the project's own documents. The project is a work in progress. Where the evidence stops, the label says so."""

[build]
  list = "never"
+++
