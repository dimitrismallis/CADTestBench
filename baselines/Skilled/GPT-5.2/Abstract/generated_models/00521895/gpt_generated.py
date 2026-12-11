
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_len = 80.0
    rect_wid = 50.0
    rect_thk = 10.0

    cyl_outer_d = 20.0
    cyl_inner_d = 12.0
    cyl_h = 25.0  # height above the top face of the rectangle

    # --- Base: rectangle extruded ---
    base = cq.Workplane("XY").rect(rect_len, rect_wid).extrude(rect_thk)

    # --- Hollow cylinder centered on the rectangle ---
    # Build a tube by extruding two concentric circles (outer minus inner)
    tube = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .circle(cyl_outer_d / 2.0)
        .circle(cyl_inner_d / 2.0)
        .extrude(cyl_h)
    )

    final_result = tube
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521895/gpt_generated.stl")