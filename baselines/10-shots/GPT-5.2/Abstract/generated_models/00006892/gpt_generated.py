
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 200.0   # long direction (X)
    width  = 40.0    # Y
    height = 20.0    # Z

    # Semi-cylindrical cut running along the full length
    cut_radius = 10.0  # radius of the semicircle
    cut_depth_offset = 0.0  # 0 => semicircle diameter lies on the top face

    # --- Base prism ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Cut a semi-cylinder along the length (X) from the top face ---
    # Create a semicircle profile on the YZ plane located at the top face (Z = +height/2),
    # then extrude it along X and cut it from the prism.
    yz = cq.Workplane("YZ").workplane(offset=height / 2.0 - cut_depth_offset)

    # Semicircle with its diameter on the workplane's X-axis (here: Y axis in world),
    # keeping only the upper half (positive local Y) to form a "semi-circle" profile.
    semi_profile = (
        yz
        .circle(cut_radius)
        .split(keepTop=True)  # keep the upper half of the circle
        .close()
    )

    semi_cut = semi_profile.extrude(length, both=True)

    final_result = base.cut(semi_cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00006892/gpt_generated.stl")