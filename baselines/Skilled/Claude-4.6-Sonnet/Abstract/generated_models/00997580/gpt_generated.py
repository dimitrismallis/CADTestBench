
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_length = 80.0
    outer_width  = 50.0
    outer_height = 10.0  # slight extrusion for the base

    slot_length  = 40.0  # ~half of outer_length
    slot_width   = 25.0  # ~half of outer_width
    slot_depth   = 6.0   # smaller than outer_height, so slot doesn't go all the way through

    # --- Step 1: Create the base rectangular solid ---
    # Sketch a rectangle on the XY plane and extrude it upward
    base = (
        cq.Workplane("XY")
        .rect(outer_length, outer_width)
        .extrude(outer_height)
    )

    # --- Step 2: Create the slot by negatively extruding a smaller rectangle ---
    # Select the top face (>Z), place a workplane on it,
    # sketch the smaller rectangle centered there, and cut downward
    result = (
        base
        .faces(">Z")
        .workplane()
        .rect(slot_length, slot_width)
        .cutBlind(slot_depth)   # cuts downward into the solid by slot_depth
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997580/gpt_generated.stl")