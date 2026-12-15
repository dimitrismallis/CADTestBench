
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    height = 0.75
    outer_d = 0.85714
    inner_d = 0.535714

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0

    # Build as an outer cylinder, then cut an inner through-hole
    final_result = (
        cq.Workplane("XY")
        .circle(outer_r)
        .extrude(height)
        .faces(">Z")
        .workplane()
        .hole(inner_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00004495/gpt_generated.stl")