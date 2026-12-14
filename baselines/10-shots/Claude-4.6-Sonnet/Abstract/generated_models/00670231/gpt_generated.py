
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    width = 100   # mm (X direction)
    height = 60   # mm (Y direction)
    depth = 10    # mm (extrusion depth)

    # Hole parameters
    hole_diameter = 15  # mm
    # Shift the hole slightly to the left (negative X direction)
    x_offset = -10  # mm offset from center toward the left

    result = (
        cq.Workplane("XY")
        # Draw and extrude the rectangle
        .rect(width, height)
        .extrude(depth)
        # Select the top face and add a through-hole offset to the left
        .faces(">Z").workplane()
        .center(x_offset, 0)          # shift origin slightly left of center
        .hole(hole_diameter)          # drill through-hole
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670231/gpt_generated.stl")