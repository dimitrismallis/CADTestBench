
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    handle_len = 140.0          # distance between the two circular end centers
    handle_w   = 22.0           # width of the rectangular handle section

    end1_d = 40.0               # larger ring OD
    end2_d = 34.0               # smaller ring OD

    thickness = 8.0             # extrusion thickness

    hole1_d = 22.0              # larger end hole ID
    hole2_d = 18.0              # smaller end hole ID

    # Derived
    r1 = end1_d / 2.0
    r2 = end2_d / 2.0
    half_w = handle_w / 2.0
    x1 = -handle_len / 2.0
    x2 =  handle_len / 2.0

    # --- 2D profile: rectangle with circular ends (caps) ---
    # Build as union of a center rectangle + two end circles, then extrude.
    profile = (
        cq.Workplane("XY")
        .rect(handle_len, handle_w)
        .circle(r1).center(x2 - 0.0, 0).circle(r2)  # (temporary; will be replaced below)
    )

    # The above chaining isn't ideal for placing circles; do it explicitly with union:
    profile = (
        cq.Workplane("XY")
        .rect(handle_len, handle_w)
        .union(cq.Workplane("XY").center(x1, 0).circle(r1))
        .union(cq.Workplane("XY").center(x2, 0).circle(r2))
    )

    body = profile.extrude(thickness)

    # --- Holes in each circular end ---
    body = (
        body
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(x1, 0), (x2, 0)])
        .hole(hole1_d)  # will apply same hole to both points; we'll fix by cutting separately below
    )

    # Rebuild holes with different diameters by cutting separately
    body = (
        profile.extrude(thickness)
        .faces(">Z").workplane()
        .center(x1, 0).hole(hole1_d)
        .faces(">Z").workplane()
        .center(x2, 0).hole(hole2_d)
    )

    final_result = body
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997229/gpt_generated.stl")