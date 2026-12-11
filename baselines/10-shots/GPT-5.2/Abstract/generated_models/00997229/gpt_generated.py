
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    handle_len = 140.0          # overall length between circle centers
    handle_w = 18.0             # rectangle width
    thickness = 8.0             # extrusion thickness

    # End "box" diameters (outer)
    d_big = 34.0
    d_small = 30.0

    # Hole diameters (inner)
    hole_big = 18.0
    hole_small = 16.0

    # Circle centers along X
    xL = -handle_len / 2.0
    xR =  handle_len / 2.0

    # Build 2D profile: rectangle + two end circles (union)
    profile = (
        cq.Workplane("XY")
        .rect(handle_len, handle_w)
        .union(cq.Workplane("XY").center(xL, 0).circle(d_big / 2.0))
        .union(cq.Workplane("XY").center(xR, 0).circle(d_small / 2.0))
    )

    # Extrude and cut the two end holes
    result = (
        profile
        .extrude(thickness)
        .faces(">Z").workplane()
        .pushPoints([(xL, 0), (xR, 0)])
        .hole(hole_big, depth=thickness)  # first hole uses hole_big; second will be overridden below
    )

    # CadQuery's .hole() applies same diameter to all points, so cut holes separately
    result = (
        profile.extrude(thickness)
        .faces(">Z").workplane()
        .center(xL, 0).hole(hole_big)
        .faces(">Z").workplane()
        .center(xR, 0).hole(hole_small)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997229/gpt_generated.stl")