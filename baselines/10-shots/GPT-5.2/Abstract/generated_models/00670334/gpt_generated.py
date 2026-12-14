
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    length = 80.0
    width = 50.0
    thickness = 10.0
    hole_diameter = 12.0

    # Sketch rectangle on XY, extrude, then add a centered through-hole
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670334/gpt_generated.stl")