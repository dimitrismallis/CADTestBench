
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    length = 80.0
    width = 40.0
    corner_radius = 8.0
    height = 20.0

    # Create a rounded rectangle profile on XY, then extrude in +Z
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices()
        .fillet(corner_radius)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00004154/gpt_generated.stl")