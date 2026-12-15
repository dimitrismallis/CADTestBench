
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    square_size = 40.0      # outer square side length
    thickness   = 2.0       # extrude thickness to make it a 3D part
    hole_w      = 6.0       # inner rectangle width
    hole_h      = 3.0       # inner rectangle height

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(thickness)
        .faces(">Z").workplane()
        .rect(hole_w, hole_h)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00037161/gpt_generated.stl")