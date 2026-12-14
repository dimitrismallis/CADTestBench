
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    d1 = 0.059646
    h1 = 0.750036

    d2 = d1 / 2.0                 # ~0.029823
    h2 = h1 * 5.0                 # ~3.75018

    r1 = d1 / 2.0
    r2 = d2 / 2.0

    # Large cylinder (base at Z=0, extruded upward)
    large_cyl = cq.Workplane("XY").circle(r1).extrude(h1)

    # Smaller, longer cylinder attached to the bottom of the large cylinder (extends downward)
    small_cyl = (
        cq.Workplane("XY")
        .circle(r2)
        .extrude(-h2)   # negative extrude to go below the bottom face at Z=0
    )

    final_result = large_cyl.union(small_cyl)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521217/gpt_generated.stl")