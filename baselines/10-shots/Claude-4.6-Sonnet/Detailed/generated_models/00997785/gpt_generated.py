
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Step 1: Create the hexagonal base
    # A regular hexagon with side length 1.50001
    hex_side = 1.50001
    hex_height = 0.409382

    # Draw hexagon using polygon (6 sides)
    hex_base = (
        cq.Workplane("XY")
        .polygon(6, hex_side * 2)  # CadQuery polygon uses circumradius (distance from center to vertex)
        # Actually for a regular hexagon, circumradius = side length
        .extrude(hex_height)
    )

    # Step 2: Create the square top
    # Square with side length 0.867904, rotated 45 degrees, placed on top of hexagon
    square_side = 0.867904
    square_height = 0.272921

    # Create the square on top of the hexagon, rotated 45 degrees
    square_top = (
        cq.Workplane("XY")
        .workplane(offset=hex_height)
        .transformed(rotate=cq.Vector(0, 0, 45))
        .rect(square_side, square_side)
        .extrude(square_height)
    )

    # Combine the two shapes
    result = hex_base.union(square_top)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997785/gpt_generated.stl")