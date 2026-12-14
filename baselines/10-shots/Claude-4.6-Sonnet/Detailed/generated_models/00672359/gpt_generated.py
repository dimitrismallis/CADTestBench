
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side = 0.32592
    extrude_depth = 0.023387

    # Square vertices (bottom-left origin):
    # (0, 0), (side, 0), (side, side), (0, side)
    
    # Right-angle triangle attached to the top of the square:
    # The triangle shares the top edge of the square: from (0, side) to (side, side)
    # It's a right-angle triangle with both right-angle edges equal to 'side'
    # One shorter right-angle edge aligns with the square's top edge (horizontal, length = side)
    # The other right-angle edge goes upward (vertical, length = side)
    # Triangle vertices: (0, side), (side, side), (side, 2*side)
    # This forms a right angle at (side, side)
    
    # Combined polygon (irregular rhombus shape):
    # (0, 0) -> (side, 0) -> (side, side) -> (side, 2*side) -> (0, side) -> (0, 0)
    
    pts = [
        (0, 0),
        (side, 0),
        (side, side),
        (side, 2 * side),
        (0, side),
        (0, 0),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672359/gpt_generated.stl")