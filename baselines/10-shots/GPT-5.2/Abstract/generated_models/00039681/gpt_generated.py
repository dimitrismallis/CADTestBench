
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_d = 30.0                 # constant outer diameter for the whole pipe
    total_len = 40.0               # total pipe length
    half_len = total_len / 2.0

    # Two distinct inner diameters, with one ~2/3 of the other
    inner_d_large = 18.0
    inner_d_small = (2.0 / 3.0) * inner_d_large  # ~2/3 relationship

    # --- First half: smaller hole diameter ---
    first_half = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .circle(inner_d_small / 2.0)
        .extrude(half_len)
    )

    # --- Second half: larger hole diameter, sketched on the end face of the first half ---
    result = (
        first_half
        .faces(">Z").workplane()
        .circle(outer_d / 2.0)
        .circle(inner_d_large / 2.0)
        .extrude(half_len)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00039681/gpt_generated.stl")