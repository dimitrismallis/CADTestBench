
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    width = 60.0          # overall width of the tile
    height = 40.0         # overall height of the tile
    cut_left = 12.0       # how much to cut in from the top-left corner (along X)
    cut_right = 20.0      # how much to cut in from the top-right corner (along X)
    thickness = 3.0       # extrusion thickness

    # Irregular hexagon made from a rectangle with the top corners cut off.
    # Points are defined CCW in the XY plane.
    x0, x1 = -width / 2.0, width / 2.0
    y0, y1 = -height / 2.0, height / 2.0

    pts = [
        (x0, y0),                 # bottom-left
        (x1, y0),                 # bottom-right
        (x1, y1 - 0.0),           # top-right original corner (will be replaced by cut)
        (x1 - cut_right, y1),     # cut point on top edge (right)
        (x0 + cut_left, y1),      # cut point on top edge (left)
        (x0, y1 - 0.0),           # top-left original corner (will be replaced by cut)
    ]

    # Build the profile and extrude
    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681547/gpt_generated.stl")