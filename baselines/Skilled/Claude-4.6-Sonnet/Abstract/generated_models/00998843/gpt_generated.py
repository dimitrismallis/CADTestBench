
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 100.0
    base_width  = 60.0
    extrude_height = 20.0

    upper_width = 40.0   # smaller width for the upper tier
    hole_diameter = 15.0

    # --- Step 1: Create the base rectangular block ---
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(extrude_height)
    )

    # --- Step 2: Create the upper rectangular block ---
    # The upper block has the same length but smaller width.
    # It is placed at one end of the base block (aligned to the +Y edge).
    # The base block spans Y from -base_width/2 to +base_width/2.
    # The upper block (upper_width) should sit at the +Y end of the base.
    # Center of upper block in Y = base_width/2 - upper_width/2
    upper_y_offset = (base_width / 2.0) - (upper_width / 2.0)

    upper = (
        cq.Workplane("XY")
        .workplane(offset=extrude_height)          # start at top of base block
        .center(0, upper_y_offset)                 # shift to the +Y end
        .rect(base_length, upper_width)
        .extrude(extrude_height)                   # extrude upward by same amount
    )

    # --- Step 3: Combine base and upper block ---
    result = base.union(upper)

    # --- Step 4: Create a circular hole through both tiers ---
    # The hole passes through the center of the upper rectangular block (in XY).
    # Center of upper block: x=0, y=upper_y_offset
    # The hole must pass through both blocks, so total depth = 2 * extrude_height.
    # We cut from the top face downward through everything.
    result = (
        result
        .faces(">Z")                               # top face of upper block
        .workplane()
        .center(0, upper_y_offset)                 # align to upper block center
        .circle(hole_diameter / 2.0)
        .cutThruAll()                              # cut through both tiers
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998843/gpt_generated.stl")