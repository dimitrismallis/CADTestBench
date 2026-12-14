
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    thickness = 12.0          # extrusion height in +Z
    leg_w = 18.0              # constant "stroke" width of the L
    v_len = 90.0              # vertical leg length (dominant)
    h_len = 35.0              # horizontal leg length (significantly smaller)
    curve_bulge = 10.0        # how much the vertical leg bows outward (+X)

    # Build an L-like profile as a single closed wire.
    # The vertical leg is slightly curved on its outer (right) side using a 3-point arc.
    #
    # Coordinate system: sketch in XY, extrude in +Z.
    # Start at bottom-left corner of the vertical leg.
    x0, y0 = 0.0, 0.0

    # Key points (outer boundary)
    p1 = (x0, y0)                         # bottom-left
    p2 = (x0 + leg_w, y0)                 # bottom-right
    p3 = (x0 + leg_w + curve_bulge, y0 + v_len * 0.5)  # arc mid (bulge)
    p4 = (x0 + leg_w, y0 + v_len)         # top-right (end of arc)
    p5 = (x0, y0 + v_len)                 # top-left
    p6 = (x0, y0 + leg_w)                 # inner corner (left side down to arm height)
    p7 = (x0 + h_len, y0 + leg_w)         # arm top-right
    p8 = (x0 + h_len, y0)                 # arm bottom-right

    profile = (
        cq.Workplane("XY")
        .moveTo(*p1)
        .lineTo(*p2)
        .threePointArc(p3, p4)            # curved outer edge of vertical leg
        .lineTo(*p5)
        .lineTo(*p6)
        .lineTo(*p7)
        .lineTo(*p8)
        .close()
    )

    final_result = profile.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00995733/gpt_generated.stl")