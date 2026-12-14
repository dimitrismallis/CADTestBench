
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    r1 = 30.0   # radius of big (base) cylinder
    h1 = 20.0   # height of big cylinder

    r2 = 24.0   # radius of second cylinder (slightly smaller diameter)
    h2 = 40.0   # height of second cylinder (taller than first)

    # --- Model ---
    # Big cylinder sits on the XY plane (base at Z=0)
    base_cyl = cq.Workplane("XY").circle(r1).extrude(h1)

    # Second cylinder connected to the center of the first cylinder's base (same base plane)
    # It is fused to the first cylinder.
    final_result = base_cyl.faces("<Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(h2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00005161/gpt_generated.stl")