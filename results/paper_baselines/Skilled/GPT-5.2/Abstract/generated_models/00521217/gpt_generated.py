
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    d1 = 40.0   # diameter of the large (first) cylinder
    h1 = 20.0   # length/height of the large (first) cylinder

    d2 = d1 / 2.0      # half the diameter
    h2 = 5.0 * h1      # five times the length

    # --- Model ---
    # Large cylinder, extruded upward from the XY plane
    large_cyl = cq.Workplane("XY").circle(d1 / 2.0).extrude(h1)

    # Smaller, longer cylinder attached to the bottom face of the first cylinder,
    # extruded downward
    final_result = (
        large_cyl
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .circle(d2 / 2.0)
        .extrude(-h2)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521217/gpt_generated.stl")