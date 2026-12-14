
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.5
    width = 1.02857
    height = 0.17143

    hole_d = 0.095635
    inset_x = 0.263507  # inset from length edges
    inset_y = 0.219429  # inset from width edges

    # Hole center positions relative to the part center
    x = length / 2.0 - inset_x
    y = width / 2.0 - inset_y
    hole_pts = [(-x, -y), (-x, y), (x, -y), (x, y)]

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints(hole_pts)
        .hole(hole_d)  # through hole
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00006578/gpt_generated.stl")