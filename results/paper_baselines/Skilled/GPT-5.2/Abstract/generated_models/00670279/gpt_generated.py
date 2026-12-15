
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    outer_d = 40.0
    inner_d = 25.0
    length_y = 20.0  # extrusion distance along +Y

    # Create an annulus (ring) on the XZ plane, then extrude along Y
    final_result = (
        cq.Workplane("XZ")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)
        .extrude(length_y)  # normal of XZ plane is +Y
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670279/gpt_generated.stl")