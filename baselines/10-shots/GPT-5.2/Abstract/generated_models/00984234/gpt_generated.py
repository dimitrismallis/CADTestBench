
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    width = 80.0
    height = 50.0
    cut_w = 12.0
    cut_h = 10.0
    thickness = 5.0

    # Base rectangle sketch (centered on origin)
    base = cq.Workplane("XY").rect(width, height)

    # Cutouts: bottom-left and bottom-right corners
    # Bottom edge is at y = -height/2, left edge at x = -width/2, right edge at x = +width/2
    cutout_bl = (
        cq.Workplane("XY")
        .center(-width / 2 + cut_w / 2, -height / 2 + cut_h / 2)
        .rect(cut_w, cut_h)
    )
    cutout_br = (
        cq.Workplane("XY")
        .center(width / 2 - cut_w / 2, -height / 2 + cut_h / 2)
        .rect(cut_w, cut_h)
    )

    # Subtract cutouts from the sketch, then extrude
    final_result = base.cut(cutout_bl).cut(cutout_br).extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00984234/gpt_generated.stl")