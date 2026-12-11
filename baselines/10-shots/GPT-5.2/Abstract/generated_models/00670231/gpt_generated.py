
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    length = 80.0   # X direction
    width  = 50.0   # Y direction
    height = 10.0   # Z direction

    hole_diam = 12.0
    hole_x_offset = -8.0  # negative shifts hole toward the left (-X)

    # Create rectangle and extrude, then cut an offset center hole
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .faces(">Z").workplane()
        .center(hole_x_offset, 0.0)
        .hole(hole_diam)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670231/gpt_generated.stl")