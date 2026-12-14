
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 120.0
    width = 30.0
    thickness = 6.0

    hole_d = 4.0
    # Triangular hole pattern (relative to the plate center)
    hole_pts = [
        (-15.0, -6.0),
        ( 15.0, -6.0),
        (  0.0,  10.0),
    ]

    # --- Base rectangular solid ---
    plate = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
    )

    # --- Holes (through) ---
    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00996473/gpt_generated.stl")