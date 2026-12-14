
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Heart outline made from two top circles + a bottom point, then extruded.
    # Dimensions are in mm.
    w = 40.0          # overall width (approx)
    h = 35.0          # overall height (approx)
    thickness = 10.0  # extrusion height

    r = w * 0.25      # radius of the two lobes
    cx = w * 0.25     # x offset of lobe centers from origin
    cy = h * 0.20     # y position of lobe centers

    # Key points
    left_top = (-cx, cy)
    right_top = (cx, cy)
    bottom_pt = (0.0, -h * 0.55)

    # Tangency points on the circles (roughly lower-inside points)
    # These help create a smooth-ish heart using arcs.
    left_arc_end = (-w * 0.20, 0.0)
    right_arc_end = (w * 0.20, 0.0)

    heart_wire = (
        cq.Workplane("XY")
        .moveTo(*bottom_pt)
        # Left side up to left lobe
        .threePointArc((-w * 0.45, -h * 0.05), left_arc_end)
        # Arc around left lobe to top center
        .radiusArc((0.0, cy + r * 0.55), r)
        # Arc around right lobe
        .radiusArc(right_arc_end, r)
        # Right side back to bottom
        .threePointArc((w * 0.45, -h * 0.05), bottom_pt)
        .close()
    )

    final_result = heart_wire.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00857821/gpt_generated.stl")