
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    r1 = 30.0      # radius of big base cylinder
    h1 = 10.0      # height of big base cylinder
    r2 = 24.0      # radius of smaller top cylinder
    h2 = 6.0       # height of smaller top cylinder

    # --- Model ---
    base = cq.Workplane("XY").circle(r1).extrude(h1)

    top = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(r2).extrude(h2)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00004935/gpt_generated.stl")