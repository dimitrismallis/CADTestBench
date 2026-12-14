
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # L-shaped bracket dimensions
    total_height = 60    # Total height of the vertical arm
    total_width  = 50    # Total width of the horizontal arm
    thickness    = 10    # Thickness of both arms
    depth        = 20    # Extrusion depth (width of the bracket)

    # Define the L-shape as a closed 2-D polyline in the XY plane.
    # Origin is at the bottom-left corner of the L.
    #
    #  (0,60) ──── (10,60)
    #    │              │
    #    │              │
    #    │         (10,10)──── (50,10)
    #    │                         │
    #  (0,0)  ──────────────── (50,0)
    #
    pts = [
        (0,          0),
        (total_width, 0),
        (total_width, thickness),
        (thickness,   thickness),
        (thickness,   total_height),
        (0,           total_height),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00996329/gpt_generated.stl")