
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 80.0
    rect_wid = 30.0
    thickness = 6.0

    cyl_d = 10.0
    cyl_r = cyl_d / 2.0
    cyl_spacing = 4.0  # gap between the two cylinders

    # Place the two cylinders near one end of the rectangle (the +X end)
    end_margin_x = 12.0  # distance from rectangle end to cylinder centers
    y_offset = 0.0       # keep centered in Y

    # Cylinder center positions
    x_c = rect_len / 2.0 - end_margin_x
    y1 = y_offset - (cyl_r + cyl_spacing / 2.0)
    y2 = y_offset + (cyl_r + cyl_spacing / 2.0)

    # --- Base plate ---
    base = cq.Workplane("XY").rect(rect_len, rect_wid).extrude(thickness)

    # --- Two cylinders on top of the base ---
    cylinders = (
        base.faces(">Z")
        .workplane()
        .pushPoints([(x_c, y1), (x_c, y2)])
        .circle(cyl_r)
        .extrude(thickness)
    )

    final_result = cylinders
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00986814/gpt_generated.stl")