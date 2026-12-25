+++
title = "memviz architecture explorer"
description = "From a build to a memory map and a CI budget: select a part or a connection, or play two walks step by step, each labelled with how it was checked."
url = "/memviz/explorer/"
layout = "explorer"

[params]
  data = "explorer-data/memviz.yaml"
  data_asset = true
  base = "/projects/microcontrollers/arm-cortex-m/memviz/"
  about = "/resources/memviz-explorer/"
  intro = "How memviz turns a build into a memory map and a CI budget, as documented on {date}. The labels say how each part was checked: on a board, on the host, only inferred, or failed a blind test."
  source = "written from the memviz repository's README and specification. The presence and tz commands are experimental."

[build]
  list = "never"
+++
