
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    square_size = 50.0
    thickness = 2.0

    # Tiny rectangular cutout in the center
    cut_w = 6.0
    cut_h = 3.0

    final_result = (
        cq.Workplane("XY")
        # Make a square plate
        .rect(square_size, square_size)
        .extrude(thickness)
        # Cut a small rectangular "empty" hole through the center
        .faces(">Z").workplane()
        .rect(cut_w, cut_h)
        .cutThruAll()
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00037161/gpt_generated.stl")