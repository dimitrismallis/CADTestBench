
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    square_size = 40.0      # side length of the square
    thickness = 3.0         # slight extrusion height
    hole_diameter = 1.0     # very small center hole

    final_result = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(thickness)
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672804/gpt_generated.stl")