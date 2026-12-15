
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_radius = 10.0
    cyl_height = 40.0

    big_circle_radius = 16.0  # larger than cylinder radius
    big_circle_thickness = 6.0
    # place the larger circle near the top of the cylinder (slightly below the top face)
    big_circle_z_from_base = cyl_height - 4.0

    # --- Base cylinder ---
    result = (
        cq.Workplane("XY")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Larger circle near the top, extruded (unioned) ---
    result = (
        result
        .faces(">Z").workplane(offset=big_circle_z_from_base - cyl_height)  # offset from top face
        .circle(big_circle_radius)
        .extrude(big_circle_thickness, combine=True)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00982481/gpt_generated.stl")