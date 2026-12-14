
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Wrench dimensions
    wrench_length = 120.0   # total length
    handle_width  = 12.0    # width of the rectangular handle
    thickness     = 8.0     # extrusion thickness

    # Small end (left)
    small_outer_r = 10.0
    small_inner_r =  6.0

    # Large end (right)
    large_outer_r = 14.0
    large_inner_r =  9.0

    # Centers of the two circular ends along X
    left_cx  = -(wrench_length / 2 - small_outer_r)
    right_cx =  (wrench_length / 2 - large_outer_r)

    hw = handle_width / 2   # half-width of handle

    # ----------------------------------------------------------------
    # Build the 2-D profile as a closed wire using a path of edges
    # ----------------------------------------------------------------
    # We'll construct the outline by:
    #   • two straight lines along the top and bottom of the handle
    #   • two circular arcs (one per end) closing the outline
    # The arcs are the "outer" semicircles of each boss.

    # Key tangent points where the straight handle meets each circle:
    #   For a circle centred at (cx, 0) with radius r, the tangent
    #   points at y = ±hw are at x = cx ± sqrt(r²-hw²)
    def tangent_x(cx, r, hw):
        return cx + math.sqrt(r**2 - hw**2)   # right-side tangent
        # left-side tangent would be cx - sqrt(...)

    # Left (small) end – arc sweeps the LEFT half of the circle
    lx_right = left_cx  + math.sqrt(small_outer_r**2 - hw**2)
    # Right (large) end – arc sweeps the RIGHT half of the circle
    rx_left  = right_cx - math.sqrt(large_outer_r**2 - hw**2)

    # Four corner points of the straight handle section
    # (going clockwise from top-left)
    p_tl = (lx_right,  hw)   # top-left  of handle
    p_tr = (rx_left,   hw)   # top-right of handle
    p_br = (rx_left,  -hw)   # bottom-right of handle
    p_bl = (lx_right, -hw)   # bottom-left  of handle

    profile = (
        cq.Workplane("XY")
        .moveTo(*p_tl)
        .lineTo(*p_tr)
        # Right (large) arc: from p_tr, sweep clockwise around right_cx
        .threePointArc((right_cx + large_outer_r, 0), p_br)
        .lineTo(*p_bl)
        # Left (small) arc: from p_bl, sweep clockwise around left_cx
        .threePointArc((left_cx - small_outer_r, 0), p_tl)
        .close()
    )

    # Extrude the profile
    wrench = profile.extrude(thickness)

    # ----------------------------------------------------------------
    # Cut the hex / circular holes in each boss
    # ----------------------------------------------------------------
    # Small-end hole
    wrench = (
        wrench
        .faces(">Z").workplane()
        .moveTo(left_cx, 0)
        .circle(small_inner_r)
        .cutThruAll()
    )

    # Large-end hole
    wrench = (
        wrench
        .faces(">Z").workplane()
        .moveTo(right_cx, 0)
        .circle(large_inner_r)
        .cutThruAll()
    )

    return wrench

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997229/gpt_generated.stl")