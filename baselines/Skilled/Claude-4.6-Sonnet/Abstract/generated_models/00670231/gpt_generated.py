
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 80.0       # rectangle length (X direction)
    width  = 50.0       # rectangle width (Y direction)
    height = 15.0       # extrusion height
    hole_diameter = 12.0

    # Offset the hole slightly to the left (negative X direction)
    # Center of rectangle is at (0,0), shift hole left by 10mm
    hole_offset_x = -10.0  # negative = left side
    hole_offset_y = 0.0    # centered in Y

    # --- Model ---
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .faces(">Z")
        .workplane()
        .center(hole_offset_x, hole_offset_y)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670231/gpt_generated.stl")