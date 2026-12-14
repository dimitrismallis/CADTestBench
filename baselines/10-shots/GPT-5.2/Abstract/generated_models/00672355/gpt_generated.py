
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_d = 50.0
    cyl_h = 30.0

    rect_w = 0.8 * cyl_d          # ~4/5 of cylinder diameter
    rect_h = 0.1 * rect_w         # ~1/10 of rectangle width
    rect_extrude = 0.5 * cyl_h    # ~half the cylinder height

    # --- Base cylinder ---
    base = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # --- Top rectangular boss, centered on cylinder axis ---
    boss = (
        base.faces(">Z")
        .workplane()
        .rect(rect_w, rect_h, centered=True)
        .extrude(rect_extrude)
    )

    final_result = boss
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672355/gpt_generated.stl")