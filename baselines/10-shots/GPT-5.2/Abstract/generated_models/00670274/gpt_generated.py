
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    rect_w = 80.0
    rect_h = 50.0
    thickness = 10.0

    cutout_size = 8.0   # square cutout side length
    cutout_depth = thickness  # through cut

    # Base rectangle sketch -> extrude
    base = (
        cq.Workplane("XY")
        .rect(rect_w, rect_h)
        .extrude(thickness)
    )

    # Create 4 square cutouts at the corners (inset by half the cutout size)
    dx = rect_w / 2.0 - cutout_size / 2.0
    dy = rect_h / 2.0 - cutout_size / 2.0
    corner_pts = [( dx,  dy), (-dx,  dy), (-dx, -dy), ( dx, -dy)]

    result = (
        base
        .faces(">Z").workplane()
        .pushPoints(corner_pts)
        .rect(cutout_size, cutout_size)
        .cutBlind(-cutout_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670274/gpt_generated.stl")