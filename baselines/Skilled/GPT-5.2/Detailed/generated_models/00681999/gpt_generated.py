
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_w = 0.75   # width in X
    rect_h = 0.5    # height in Y
    cut_s  = 0.25   # square cutout side
    depth  = 0.25   # extrusion depth in +Z

    # Rectangle centered at origin in XY.
    # Square cutout centered in X, with its top edge at the rectangle's top edge (y=+rect_h/2),
    # so its center is at y = rect_h/2 - cut_s/2.
    cut_center_y = rect_h / 2.0 - cut_s / 2.0

    final_result = (
        cq.Workplane("XY")
        .rect(rect_w, rect_h)
        .center(0, cut_center_y)
        .rect(cut_s, cut_s)
        .cutThruAll()          # cut the square out of the 2D profile
        .extrude(depth)        # extrude remaining shape to 3D
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681999/gpt_generated.stl")