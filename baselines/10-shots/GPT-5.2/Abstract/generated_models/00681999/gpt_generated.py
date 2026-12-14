
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_w = 120.0
    rect_h = rect_w * (2.0 / 3.0)   # height about 2/3 of width
    thickness = 10.0

    # Square cutout about 1/3 of rectangle "size" (use width as reference)
    sq = rect_w / 3.0

    # Place square so its top edge is coincident with the center of the top edge of the rectangle:
    # Rectangle is centered at origin, so top edge is at y = +rect_h/2 and its center is at x=0.
    # For a square centered at (0, y0), its top edge is at y0 + sq/2.
    # Set y0 so y0 + sq/2 = rect_h/2  => y0 = rect_h/2 - sq/2
    sq_center_y = rect_h / 2.0 - sq / 2.0

    # --- Build 2D profile then extrude ---
    profile = (
        cq.Workplane("XY")
        .rect(rect_w, rect_h)
        .cut(
            cq.Workplane("XY")
            .center(0, sq_center_y)
            .rect(sq, sq)
        )
    )

    final_result = profile.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681999/gpt_generated.stl")