
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    length = 0.9   # X
    width  = 1.5   # Y
    height = 0.75  # Z

    hole_dia = 0.45
    offset_x = -0.075  # left from center along X

    # Base solid
    base = cq.Workplane("XY").box(length, width, height)

    # Hole (through all), positioned slightly left of center
    result = (
        base
        .faces(">Z").workplane()
        .center(offset_x, 0)
        .hole(hole_dia)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670231/gpt_generated.stl")