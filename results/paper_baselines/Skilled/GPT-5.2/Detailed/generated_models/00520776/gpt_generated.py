
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    height = 0.381001
    outer_d = 1.5
    hole_d = 0.060198

    # --- Model: outer cylinder (positive extrusion), then inner hole (negative extrusion) ---
    final_result = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .extrude(height)  # positive extrusion to form the cylinder
        .faces(">Z").workplane()
        .circle(hole_d / 2.0)
        .cutThruAll()     # negative extrusion through entire height
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520776/gpt_generated.stl")