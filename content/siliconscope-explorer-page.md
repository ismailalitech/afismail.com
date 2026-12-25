+++
title = "SiliconScope architecture explorer"
description = "One test source run on a reference model and two simulators: select a part or a connection, or play two walks step by step."
url = "/siliconscope/explorer/"
layout = "explorer"

[params]
  data = "explorer-data/siliconscope.yaml"
  data_asset = true
  base = "/projects/fpga-soc/simulation/siliconscope/"
  about = "/resources/siliconscope-explorer/"
  intro = "One test source run on a Python reference model and on RTL under two simulators, as documented on {date}. Simulation only; the acceptance covers one AXI-Lite register bank."
  source = "written from the project's own documents and review. The source is not public."

[build]
  list = "never"
+++
