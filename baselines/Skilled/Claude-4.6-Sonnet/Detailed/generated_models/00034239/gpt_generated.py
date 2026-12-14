
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5        # X dimension
    width = 1.2         # Y dimension
    height = 0.15       # Z dimension

    large_hole_dia = 0.675
    small_hole_dia = 0.1968

    margin = 0.033      # spacing from edges of rectangle for small holes

    # --- Base rectangular prism ---
    result = cq.Workplane("XY").box(length, width, height)

    # --- Large central hole (centered in the rectangle) ---
    result = (
        result
        .faces(">Z").workplane()
        .circle(large_hole_dia / 2)
        .cutThruAll()
    )

    # --- Small hole positions ---
    # Small holes are spaced 0.033 units from the left and right edges of the rectangle.
    # The small hole center is at:
    #   x = ±(length/2 - margin - small_hole_dia/2)
    # y = 0 (centered vertically)

    small_hole_x = length / 2 - margin - small_hole_dia / 2
    small_hole_y = 0.0

    # Left small hole (negative X side)
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(-small_hole_x, small_hole_y)])
        .circle(small_hole_dia / 2)
        .cutThruAll()
    )

    # Right small hole (positive X side)
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(small_hole_x, small_hole_y)])
        .circle(small_hole_dia / 2)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00034239/gpt_generated.stl")