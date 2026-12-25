+++
title = "Hardware Security Platform architecture explorer"
description = "Every component and connection of the experimental security subsystem in the fabric of a PolarFire SoC: select a block or a line, or play four walks step by step, each step labelled with where its claim comes from."
url = "/hsp/explorer/"
layout = "explorer"

[params]
  data = "hsp/architecture.yaml"
  base = "/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/"
  about = "/resources/hsp-explorer/"
  intro = """The experimental security subsystem in the fabric of a PolarFire SoC, design version {version}, as documented on {date}. Select a component or a connection, or play a walk step by step. Every component, connection and step carries a label that says where the claim comes from: measured on the board, formal proof, simulation only, undecided, or not satisfied."""
  source = """written from the project's own documents. The project is experimental and not a production root of trust. Where the evidence stops, the label says so."""

[build]
  list = "never"
+++
