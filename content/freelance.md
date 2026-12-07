+++
# Name of the page in breadcrumbs and search results.
title = "Freelance"
# The sentence under the headline.
description = "AFI is a one-person engineering lab. I take on freelance work in firmware, FPGA/SoC integration and embedded security, and the person you write to is the person who does the work."

[params]
  # The large headline at the top of the page.
  headline = "Freelance engineering for embedded products"
  # The title shown in the browser tab and in search results.
  head_title = "Freelance firmware, FPGA and embedded security engineering"
  # The sentence under "Work with me" on the home page.
  home_text = "I take on freelance engineering in firmware, FPGA/SoC integration and embedded security."
  # Draws this page with its own layout (layouts/_partials/freelance.html).
  view = "freelance"
  # The contact block at the end of the page.
  contact = true
  contact_title = "Discuss a project"
  contact_text = "Tell me the hardware or platform, the current issue or goal, and your timeline. Write to"

  # The sentence under "What I cover".
  cover_intro = "Three areas, taken one at a time or together where firmware, fabric and security meet."

  # Typical requests (the section "When teams get in touch").
  requests = [
    "A board that does not come up, or firmware that crashes and nobody can say why.",
    "Firmware to write or restructure, bare-metal or on an RTOS.",
    "A processor system and FPGA fabric that have to work together.",
    "HDL that needs a design review or a verification plan.",
    "A product that needs TrustZone, secure boot, or proof that its protections work.",
    "C or C++ that needs a review for memory safety.",
  ]

  # The lists below each start with [[params.name]]. Keep them after the lines above:
  # a plain line placed under one of them would be read as part of that list.

  # The areas of work. Add, remove or reword freely; list only what is really offered.
  [[params.disciplines]]
    title = "Firmware & RTOS"
    text = "Drivers, board bring-up and fault debugging, bare-metal or on an RTOS, on Arm Cortex-M, Cortex-A and Cortex-R, RISC-V and other cores."
  [[params.disciplines]]
    title = "FPGA & SoC"
    text = "HDL design and verification, timing closure, processor integration, and design optimisation, for example to raise bandwidth."
  [[params.disciplines]]
    title = "Secure design"
    text = "Security designed for the hardware you have chosen and for your constraints."

  # The ways to work together.
  [[params.formats]]
    title = "A defined project"
    text = "A piece of work with an agreed result: a driver, a board bring-up, or a subsystem. Scope, deliverables and schedule are written down before work starts."
  [[params.formats]]
    title = "Support for your team"
    text = "I work alongside your team for a set period, on your hardware and in your repository: a hard bug, a bring-up, or extra hands before a deadline."
  [[params.formats]]
    title = "A review"
    text = "An independent look at a design, at firmware or at a security architecture. You receive a written report: what was found, how serious it is, and what I recommend."

  # How a project runs, step by step.
  [[params.steps]]
    title = "You describe the need"
    text = "Three things are enough: the hardware or platform, the current issue or goal, and the timeline."
  [[params.steps]]
    title = "I reply with questions or a proposal"
    text = "The proposal states the scope, the deliverables and the schedule."
  [[params.steps]]
    title = "Work starts on an agreed scope"
    text = "Nothing starts before the scope is agreed in writing. You then get regular updates and can see the work as it advances."
  [[params.steps]]
    title = "Handover"
    text = "You receive the sources and their documentation, with a walk-through for the people who will maintain them."

  # What a client can count on.
  [[params.principles]]
    title = "One person"
    text = "The person you write to is the person who does the work, from the first question to the handover."
  [[params.principles]]
    title = "Scope in writing"
    text = "What is included, and what is not, is agreed before any work starts."
  [[params.principles]]
    title = "Confidentiality"
    text = "I sign a non-disclosure agreement before you share details, if you need one."
  [[params.principles]]
    title = "Work you can maintain"
    text = "Documented sources and a handover, so your team does not depend on me afterwards."

+++
