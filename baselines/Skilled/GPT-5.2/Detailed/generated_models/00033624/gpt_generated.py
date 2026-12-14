
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.21429
    width = 0.75
    height = 0.21429

    hole_d = 0.05371
    edge_to_center_pad = 0.048699  # from each end edge (along length) to hole center

    # Hole centers along the length (X axis), symmetric about origin
    x_hole = (length / 2.0) - edge_to_center_pad
    hole_pts = [(-x_hole, 0.0), (x_hole, 0.0)]

    # --- Model ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(hole_pts)
        .hole(hole_d)  # through hole
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00033624/gpt_generated.stl")