
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side = 0.32592
    depth = 0.023387

    # Define the vertices of the combined shape (square + right triangle on top)
    # Square vertices (bottom-left going clockwise):
    # (0, 0), (side, 0), (side, side), (0, side)
    # Right triangle attached to top of square:
    # The top edge of the square goes from (0, side) to (side, side)
    # The triangle has two right-angle edges matching the square's side length
    # Right angle at (0, side), with one leg along the top of the square (horizontal)
    # and one leg going upward (vertical), apex at (0, 2*side)
    # Triangle vertices: (0, side), (side, side), (0, 2*side)
    # The hypotenuse connects (side, side) to (0, 2*side)

    # Combined polygon vertices (going around the perimeter):
    # Start at bottom-left (0, 0), go clockwise:
    # (0, 0) -> (side, 0) -> (side, side) -> (0, 2*side) -> (0, 0)
    # Wait, let me trace carefully:
    # Bottom edge: (0,0) to (side, 0)
    # Right edge of square: (side, 0) to (side, side)
    # Hypotenuse of triangle: (side, side) to (0, 2*side)
    # Left edge (square + triangle leg): (0, 2*side) to (0, 0)

    pts = [
        (0, 0),
        (side, 0),
        (side, side),
        (0, 2 * side),
    ]

    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672359/gpt_generated.stl")