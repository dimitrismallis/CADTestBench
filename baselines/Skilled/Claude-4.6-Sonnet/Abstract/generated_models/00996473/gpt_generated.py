
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0
    rect_width  = 30.0
    rect_height = 5.0   # small extrusion height

    hole_diameter = 4.0

    # Triangle formation: one hole at top-center, two holes at bottom-left and bottom-right
    # Relative to the center of the rectangle
    hole_offset_x = 15.0
    hole_offset_y = 8.0

    hole_positions = [
        (0.0,          hole_offset_y),   # top-center
        (-hole_offset_x, -hole_offset_y), # bottom-left
        ( hole_offset_x, -hole_offset_y), # bottom-right
    ]

    # --- Build the base rectangular solid ---
    result = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # --- Drill three holes in a triangular formation ---
    result = (
        result
        .faces(">Z")
        .workplane()
        .pushPoints(hole_positions)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00996473/gpt_generated.stl")