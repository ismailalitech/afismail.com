+++
title = "SiliconScope: one test source for a reference model and the RTL"
description = "A thin harness that runs one seeded transaction list on a Python reference model and on RTL under two simulators, compares the answers and records what was run."
date = '2026-12-24T12:00:00+01:00'
weight = 10

[params]
  project = true
  platform = "Simulation: Icarus Verilog 12, Verilator 5.020"
  status = "Simulation only"
  problem = "A test written for a model and a test written for the RTL drift apart, and a passing simulation does not say what was actually checked."
  role = "Built and reviewed with AI agents, under acceptance rules written down before the runs."
  result = "For one AXI-Lite register bank: a second review caught 154 of 163 seeded mutants on each of two simulators, against a required 90 per cent. The first review had failed it at 88.0 and 83.7 per cent."
  hardware = "None. No FPGA and no board."
  tools = "Python (standard library), Icarus Verilog, Verilator"
  action = "/resources/siliconscope-explorer/"
  action_text = "Explore the architecture"
+++

## What it is

One transaction-level test source runs on a Python reference model and, through one vector file, on the RTL under two
simulators. A scoreboard compares the answers, a failure comes with a command that replays it, and every run writes a
record. It does not try to be a test-plan format, a coverage database or a bus verification library; those exist
already, among them cocotb and pyucis.

## What was accepted

One small AXI-Lite register bank, in simulation. The acceptance was done by a separate review pass, an AI agent that
had built none of it. No person outside the project has reviewed it.

| Check | Result |
|---|---|
| First review, seeded mutants (target 90 %) | 88.0 % Icarus, 83.7 % Verilator: failed |
| Second review, 163 new mutants, after one rework round | 154 caught on each simulator (94.5 % counting all) |
| Survivors | 7 judged equivalent (read and simulated, not formally proved), 2 legal but one cycle slower |

"The mapped tests pass" is all a passing run means. It does not mean a requirement is covered.

## Limits

- Simulation only. Nothing about timing, clock crossings, FPGA behaviour or AXI compliance.
- The other demonstrators in the folder (FIFO, timer, interrupt controller, DMA model) are not covered by the acceptance.
- Model, RTL and tests have one author, so agreement between them is weak evidence of a correct reading of a requirement.
- The mutant rate describes one mutant set written by a reviewer who had read the tests. It is not a detection rate.
- No advantage over existing tools is claimed or was measured.
- Open after the second review: wording fixes in the tool's own output and documents, and directed tests for eight mutants that only the random tests caught.
- The source is not public.
