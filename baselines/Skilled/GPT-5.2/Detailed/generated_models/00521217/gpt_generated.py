
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    d1 = 0.059646
    h1 = 0.750036

    d2 = d1 / 2.0                 # ~0.029823
    h2 = h1 * 5.0                 # ~3.75018

    r1 = d1 / 2.0
    r2 = d2 / 2.0

    # Large cylinder: place it so its bottom sits on Z=0
    large_cyl = cq.Workplane("XY").cylinder(h1, r1, centered=(True, True, False))

    # Smaller, longer cylinder: attached to the bottom of the first cylinder,
    # extending downward from Z=0 to Z=-h2
    small_cyl = (
        cq.Workplane("XY")
        .cylinder(h2, r2, centered=(True, True, False))
        .translate((0, 0, -h2))
    )

    final_result = large_cyl.union(small_cyl)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521217/gpt_generated.stl")