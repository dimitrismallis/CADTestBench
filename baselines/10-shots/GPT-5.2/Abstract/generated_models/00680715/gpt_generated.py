
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_d = 40.0
    inner_d = 25.0
    length_x = 60.0  # extrusion distance along +X

    # Create an annulus (ring profile) on the YZ plane, then extrude along X
    final_result = (
        cq.Workplane("YZ")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)
        .extrude(length_x)  # extrudes normal to YZ plane => along +X
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00680715/gpt_generated.stl")