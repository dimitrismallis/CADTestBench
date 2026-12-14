
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_d = 30.0          # constant outer diameter of the pipe
    inner_d_large = 18.0    # larger bore diameter
    inner_d_small = (2.0/3.0) * inner_d_large  # ~2/3 of the larger bore
    half_len = 20.0         # length of each half

    outer_r = outer_d / 2.0
    r_large = inner_d_large / 2.0
    r_small = inner_d_small / 2.0

    # --- First half: smaller bore ---
    first_half = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(r_small)          # second circle makes an annulus (pipe wall)
        .extrude(half_len)
    )

    # --- Second half: larger bore, sketched on the end face of the first half ---
    final_result = (
        first_half
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(outer_r)
        .circle(r_large)
        .extrude(half_len)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00039681/gpt_generated.stl")