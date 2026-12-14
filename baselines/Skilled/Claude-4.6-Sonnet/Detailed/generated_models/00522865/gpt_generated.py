
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle
    base_length = 1.5
    base_width = 1.2
    base_height = 0.147638

    # Hollow cutout in base
    hollow_length = 0.975
    hollow_width = 0.675
    hollow_depth = 0.11811

    # Second rectangle (on top of base)
    rect2_length = 1.25274
    rect2_width = 0.982742
    rect2_height = 0.041339

    # Third rectangle (small tab)
    rect3_length = 0.059055
    rect3_width = 0.11811
    rect3_height = 0.088583

    # Position of third rectangle relative to second rectangle
    dist_from_end = 0.390573    # distance from end (along length)
    dist_from_side = 0.314204   # distance from side (along width)

    # --- Step 1: Create the base ---
    base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=(True, True, False))

    # --- Step 2: Cut hollow in center of base ---
    base = (
        base
        .faces(">Z").workplane()
        .rect(hollow_length, hollow_width)
        .cutBlind(-hollow_depth)
    )

    # --- Step 3: Add second rectangle on top of base ---
    # The second rectangle sits on top of the base
    rect2_z = base_height  # bottom of rect2 is at top of base
    rect2 = cq.Workplane("XY").box(rect2_length, rect2_width, rect2_height, centered=(True, True, False)).translate((0, 0, rect2_z))

    # Union base and rect2
    assembly = base.union(rect2)

    # --- Step 4: Add third rectangle (tab) on top of second rectangle ---
    # The third rectangle is positioned:
    # - dist_from_end from the end along length => center of rect3 along X
    # - dist_from_side from the side along width => center of rect3 along Y
    # 
    # "from the end" means from one end of rect2 along its length direction
    # End of rect2 along X: rect2_length/2
    # Center of rect3 from end: dist_from_end + rect3_length/2 from the end
    # So X position of rect3 center from rect2 center:
    #   rect2_length/2 - dist_from_end - rect3_length/2
    
    rect3_x = rect2_length / 2 - dist_from_end - rect3_length / 2
    
    # "from the side" means from one side of rect2 along its width direction
    # Side of rect2 along Y: rect2_width/2
    # Center of rect3 from side: dist_from_side + rect3_width/2 from the side
    # So Y position of rect3 center from rect2 center:
    #   rect2_width/2 - dist_from_side - rect3_width/2
    
    rect3_y = rect2_width / 2 - dist_from_side - rect3_width / 2

    # Z position: on top of rect2
    rect3_z = base_height + rect2_height

    # Create first tab
    tab1 = (
        cq.Workplane("XY")
        .box(rect3_length, rect3_width, rect3_height, centered=(True, True, False))
        .translate((rect3_x, rect3_y, rect3_z))
    )

    # --- Step 5: Mirror the third rectangle on the opposite side ---
    # Mirror about the X-axis (opposite Y side of rect2)
    tab2 = (
        cq.Workplane("XY")
        .box(rect3_length, rect3_width, rect3_height, centered

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00522865/gpt_generated.stl")