
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    hex_side = 1.50001
    hex_height = 0.409382
    square_side = 0.867904
    square_height = 0.272921
    square_rotation = 45  # degrees

    # Step 1: Create the hexagonal base
    # A regular hexagon with given side length
    hex_base = (
        cq.Workplane("XY")
        .polygon(6, hex_side * 2, circumscribed=True)  # polygon uses diameter of circumscribed circle
        .extrude(hex_height)
    )

    # Step 2: Create the square on top
    # The square is centered at the same XY origin, rotated 45 degrees
    # and extruded upward from the top of the hexagon
    square_top = (
        cq.Workplane("XY")
        .workplane(offset=hex_height)  # start at top of hexagon
        .transformed(rotate=cq.Vector(0, 0, square_rotation))
        .rect(square_side, square_side)
        .extrude(square_height)
    )

    # Combine the two parts
    final_result = hex_base.union(square_top)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997785/gpt_generated.stl")