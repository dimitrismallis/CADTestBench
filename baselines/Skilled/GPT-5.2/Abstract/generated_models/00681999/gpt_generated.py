
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_w = 90.0
    rect_h = rect_w * (2.0 / 3.0)   # height about 2/3 of width

    # Square cutout about 1/3 of rectangle "size" (use width as reference)
    sq = rect_w / 3.0

    thickness = 12.0  # extrusion height

    # --- 2D profile: rectangle minus square notch from top center ---
    # Rectangle centered at origin: top edge at y = +rect_h/2
    # Square centered on x=0, with its top edge coincident with rectangle top edge:
    # square center y = rect_h/2 - sq/2
    notch_center_y = rect_h / 2.0 - sq / 2.0

    profile = (
        cq.Workplane("XY")
        .rect(rect_w, rect_h)
        .cut(
            cq.Workplane("XY")
            .center(0, notch_center_y)
            .rect(sq, sq)
            .extrude(1)  # make a thin solid to use as a cutter in 2D plane
        )
    )

    # Extrude remaining shape
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681999/gpt_generated.stl")