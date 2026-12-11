
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # L-shaped bracket dimensions
    total_height = 100   # mm - vertical arm height
    total_width  = 80    # mm - horizontal arm width
    thickness    = 12    # mm - wall thickness of both arms
    depth        = 20    # mm - extrusion depth (into the page)

    # Draw the L-shape as a closed 2-D sketch on the XY plane.
    # Origin is at the bottom-left corner of the L.
    #
    #  (0,H) +---------+ (T,H)
    #        |         |
    #        |  vert.  |
    #        |  arm    |
    #        |         |
    #  (0,T) +----+----+----------+ (W,T)
    #        |    horiz. arm      |
    #  (0,0) +--------------------+ (W,0)
    #
    # where H = total_height, W = total_width, T = thickness

    H = total_height
    W = total_width
    T = thickness

    # Define the 6 vertices of the L-profile (counter-clockwise)
    pts = [
        (0, 0),   # bottom-left
        (W, 0),   # bottom-right
        (W, T),   # inner bottom-right
        (T, T),   # inner corner
        (T, H),   # top-right of vertical arm
        (0, H),   # top-left
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672291/gpt_generated.stl")