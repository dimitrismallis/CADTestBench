
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    side = 1.00328
    n = 8
    height = 0.271665

    rot_z_deg = 22.4
    rot_x_deg = -90.0

    tx, ty, tz = (-0.176576, 0.0, 0.286546)

    # Regular n-gon: side length s relates to circumradius R by s = 2*R*sin(pi/n)
    R = side / (2.0 * math.sin(math.pi / n))

    # --- Build octagon and extrude ---
    solid = (
        cq.Workplane("XY")
        .polygon(n, 2.0 * R)   # polygon expects circumscribed circle diameter
        .extrude(height)
    )

    # --- Rotate then translate ---
    solid = (
        solid
        .rotate((0, 0, 0), (0, 0, 1), rot_z_deg)
        .rotate((0, 0, 0), (1, 0, 0), rot_x_deg)
        .translate((tx, ty, tz))
    )

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670441/gpt_generated.stl")