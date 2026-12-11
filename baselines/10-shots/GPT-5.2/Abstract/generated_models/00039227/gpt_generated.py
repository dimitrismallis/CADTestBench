
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    cyl_diameter = 40.0
    cyl_height = 30.0

    # Rectangular cutout (empty rectangle / rectangular hole) centered in the cylinder
    rect_width = 16.0   # X size
    rect_length = 10.0  # Y size

    final_result = (
        cq.Workplane("XY")
        # Cylinder
        .circle(cyl_diameter / 2.0)
        .extrude(cyl_height)
        # Cut a centered rectangular through-hole
        .faces(">Z").workplane()
        .rect(rect_width, rect_length)
        .cutThruAll()
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00039227/gpt_generated.stl")