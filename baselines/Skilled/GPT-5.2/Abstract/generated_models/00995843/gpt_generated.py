
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    r1 = 20.0          # radius of main (lower) cylinder
    h1 = 30.0          # height of main cylinder
    r2 = r1 / 2.0      # radius of upper cylinder
    h2 = 12.0          # height of upper cylinder (smaller than h1)

    # --- Model ---
    base = cq.Workplane("XY").circle(r1).extrude(h1)

    final_result = (
        base
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .circle(r2)
        .extrude(h2)   # extrude outward (+Z) from the top face
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00995843/gpt_generated.stl")