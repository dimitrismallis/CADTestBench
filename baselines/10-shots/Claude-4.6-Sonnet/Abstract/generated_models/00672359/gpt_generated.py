
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the side length of the square
    side = 30.0
    extrude_depth = 5.0

    # The shape consists of:
    # - A square with vertices at (0,0), (side,0), (side,side), (0,side)
    # - A right-angle triangle on top of the square, with:
    #   - One shorter right-angle edge connected to the top of the square (length = side)
    #   - The other shorter right-angle edge also = side (going horizontally)
    #   - Right angle at top-left of the triangle: (0, side)
    #   - The triangle vertices: (0, side), (0, 2*side), (side, side)
    #     This gives a right angle at (0, side), with legs of length 'side' each

    # Combined polygon vertices (in order):
    # Start at bottom-left of square, go clockwise or counter-clockwise
    # Square: (0,0) -> (side,0) -> (side,side) -> (0,side)
    # Triangle on top: (0,side) -> (0, 2*side) -> (side, side)
    # The top edge of the square is from (0,side) to (side,side)
    # Triangle shares this edge, with right angle at (0, side)
    # Triangle vertices: (0,side), (side,side), (0, 2*side)
    
    # Full polygon (counter-clockwise):
    # (0, 0) -> (side, 0) -> (side, side) -> (0, 2*side) -> (0, 0)
    # This merges the square and triangle into one polygon

    pts = [
        (0, 0),
        (side, 0),
        (side, side),
        (0, 2 * side),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672359/gpt_generated.stl")