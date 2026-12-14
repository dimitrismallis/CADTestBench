
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    rect_h = 0.2727275
    rect_len = 0.477273

    tri_base = 0.204545
    prism_width = 0.75  # extrusion distance (+Z)

    # Derived: symmetric "house" pentagon
    # Rectangle width is rect_len; triangle base is centered on top edge of rectangle.
    xL = -rect_len / 2.0
    xR =  rect_len / 2.0
    y0 = 0.0
    y1 = rect_h

    xbL = -tri_base / 2.0
    xbR =  tri_base / 2.0

    # Choose a reasonable triangle height since only base length is specified.
    # Here: make the roof height equal to half the triangle base (isosceles with 45° sides).
    tri_h = tri_base / 2.0
    y2 = y1 + tri_h

    # 2D pentagon points (counter-clockwise), "house" profile:
    # bottom-left -> bottom-right -> top-right of rectangle -> right base of triangle
    # -> apex -> left base of triangle -> top-left of rectangle -> close
    pts = [
        (xL,  y0),
        (xR,  y0),
        (xR,  y1),
        (xbR, y1),
        (0.0, y2),
        (xbL, y1),
        (xL,  y1),
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_width)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670105/gpt_generated.stl")