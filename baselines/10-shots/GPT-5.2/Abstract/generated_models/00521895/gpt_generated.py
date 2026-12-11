
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    rect_len = 80.0
    rect_wid = 50.0
    rect_thk = 10.0

    cyl_outer_d = 30.0
    cyl_inner_d = 20.0
    cyl_h = 20.0  # height of the hollow cylinder above the plate

    # Base rectangular solid
    plate = (
        cq.Workplane("XY")
        .rect(rect_len, rect_wid)
        .extrude(rect_thk)
    )

    # Hollow cylinder centered on the plate, built on the top face
    tube = (
        plate.faces(">Z").workplane()
        .circle(cyl_outer_d / 2.0)
        .circle(cyl_inner_d / 2.0)
        .extrude(cyl_h)
    )

    final_result = tube
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521895/gpt_generated.stl")