
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    side_len = 1.5
    height = 0.016238
    n_sides = 6

    # For a regular polygon, CadQuery's polygon() takes the diameter of the circumscribed circle.
    # side length s relates to circumradius R by: s = 2*R*sin(pi/n)
    # so R = s / (2*sin(pi/n)), and diameter D = 2R = s / sin(pi/n)
    circ_diam = side_len / math.sin(math.pi / n_sides)

    final_result = (
        cq.Workplane("XY")
        .polygon(n_sides, circ_diam)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009823/gpt_generated.stl")