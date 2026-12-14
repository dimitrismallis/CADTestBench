
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the rectangular plate
    length = 120.0   # long dimension
    width  = 40.0    # short dimension
    height = 6.0     # small extrusion height

    # Hole parameters
    hole_diameter = 6.0   # diameter of each hole
    hole_radius   = hole_diameter / 2.0

    # Triangular formation centres (relative to plate centre)
    # One hole at the top-centre, two holes at the bottom-left and bottom-right
    tri_offset_x = 18.0   # horizontal spread of the bottom two holes
    tri_offset_y = 10.0   # vertical spread between top and bottom holes

    hole_positions = [
        (0.0,           tri_offset_y),   # top-centre
        (-tri_offset_x, -tri_offset_y),  # bottom-left
        ( tri_offset_x, -tri_offset_y),  # bottom-right
    ]

    # Build the base rectangular plate
    result = cq.Workplane("XY").box(length, width, height)

    # Cut the three holes through the plate
    for (hx, hy) in hole_positions:
        result = (
            result
            .faces(">Z").workplane()
            .center(hx, hy)
            .circle(hole_radius)
            .cutThruAll()
        )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00996473/gpt_generated.stl")