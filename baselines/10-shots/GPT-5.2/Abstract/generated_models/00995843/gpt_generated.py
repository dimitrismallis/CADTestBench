
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    r1 = 20.0          # radius of the main (lower) cylinder
    h1 = 30.0          # height of the main cylinder
    r2 = r1 / 2.0      # radius of the upper cylinder (half of r1)
    h2 = 12.0          # height of the upper cylinder (smaller than h1)

    # --- Build: large cylinder, then smaller cylinder on top ---
    result = (
        cq.Workplane("XY")
        .circle(r1)
        .extrude(h1)
        .faces(">Z").workplane()
        .circle(r2)
        .extrude(h2)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00995843/gpt_generated.stl")