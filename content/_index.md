+++
# The line shown under the name on the home page.
title = "Embedded security and FPGA engineering"

[params]
  # The sentence under the role.
  intro = "I develop and debug firmware, integrate FPGA/SoC systems, and help teams verify embedded security."

  # Behind the top of the home page runs a moving drawing of an FPGA fabric, with its hard
  # block on the right. To show a photo or a capture on the right instead: put the file in
  # static/images/, remove the "# " from the four lines below and fill them in (the caption
  # is optional). Width and height are the size of the file in pixels; they keep the page
  # from jumping while it loads.
  # hero_image = "images/polarfire-board.jpg"
  # hero_image_alt = "PolarFire SoC Discovery Kit on the bench, with a logic analyser attached"
  # hero_image_caption = "PolarFire SoC Discovery Kit, with the MSS UART on a logic analyser."
  # hero_image_size = [1600, 1200]

  # The three areas of work. "projects" lists the pages on this site (their paths) that belong to the
  # area; each is shown under the text with its own title.
  [[params.expertise]]
    title = "Firmware & RTOS"
    text = "Board bring-up, drivers and fault debugging, bare-metal or on an RTOS, on Arm Cortex-M, Cortex-A and Cortex-R, RISC-V and other cores."
    projects = [
      "/projects/microcontrollers/arm-cortex-m/cortex-m-fault-decoder",
      "/projects/microcontrollers/arm-cortex-m/tfm-realtime-cost",
      "/projects/fpga-soc/microchip-polarfire-soc/pfdaq/linux-and-rtos",
    ]
  [[params.expertise]]
    title = "FPGA & SoC"
    text = "HDL design and verification, timing closure, processor integration, and design optimisation, for example to raise bandwidth."
    projects = [
      "/projects/fpga-soc/microchip-polarfire-soc/pfdaq",
    ]
  [[params.expertise]]
    title = "Secure design"
    text = "Hardware security and embedded security: side-channel attacks, secure boot, TrustZone, debug authentication and root of trust."
    projects = [
      "/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform",
      "/projects/microcontrollers/arm-cortex-m/tfm-realtime-cost",
      "/projects/fpga-soc/microchip-polarfire-soc/pfdaq/secure-boot",
    ]

  # The three steps shown at the top of the Labs page.
  [[params.steps]]
    title = "Read the idea"
    text = "Each subject starts with a short explanation of the concept and why it matters."
  [[params.steps]]
    title = "Watch the explanation"
    text = "Where a video helps, it sits at the top of the page."
  [[params.steps]]
    title = "Run the lab"
    text = "Labs list the board and tools, give every step, and end with the result to expect."
+++
