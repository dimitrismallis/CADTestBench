
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Define an irregular pentagon in the XY plane.
    # The "bottom" edge is between p0 and p1 and is intentionally the shortest.
    p0 = (-12.0, 0.0)
    p1 = ( 12.0, 0.0)   # bottom edge length = 24 (shortest)
    p2 = ( 22.0, 18.0)
    p3 = (  6.0, 34.0)
    p4 = (-18.0, 22.0)

    pts = [p0, p1, p2, p3, p4]

    # "Height of the pentagon" interpreted as its Y-extent (topmost Y - bottommost Y)
    ys = [p[1] for p in pts]
    pent_height = max(ys) - min(ys)

    # Extrude amount: almost two times the height of the pentagon
    extrude_h = 1.9 * pent_height

    # Build the prism
    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_h)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998398/gpt_generated.stl")