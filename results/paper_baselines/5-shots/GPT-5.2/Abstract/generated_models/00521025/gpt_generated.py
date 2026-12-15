
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_w = 80.0          # overall rectangle width (X)
    rect_h = 50.0          # overall rectangle height (Y)
    thickness = 3.0        # slight extrusion in +Z

    # Hole is 1/8th the size of the original rectangle (interpreted as 1/8th in each linear dimension)
    hole_w = rect_w / 8.0  # horizontal hole width
    hole_h = rect_h / 8.0  # vertical hole height

    # Place the hole "close to the bottom" edge, centered in X, near -Y
    bottom_margin = rect_h * 0.10  # 10% up from the bottom edge
    hole_center_y = -rect_h / 2.0 + bottom_margin + hole_h / 2.0

    result = (
        cq.Workplane("XY")
        # Base rectangle, extruded slightly
        .rect(rect_w, rect_h)
        .extrude(thickness)
        # Cut the rectangular hole from the top face
        .faces(">Z").workplane()
        .center(0, hole_center_y)
        .rect(hole_w, hole_h)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521025/gpt_generated.stl")