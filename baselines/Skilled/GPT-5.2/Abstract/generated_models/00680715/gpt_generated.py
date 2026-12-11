
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_d = 30.0   # outer diameter of ring (mm)
    inner_d = 20.0   # inner diameter of ring (mm)
    length_x = 50.0  # extrusion length along +X (mm)

    # --- Model ---
    # Create an annulus (ring) sketch on the YZ plane, then extrude along X.
    final_result = (
        cq.Workplane("YZ")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)
        .extrude(length_x)  # extrudes normal to YZ plane => along +X
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00680715/gpt_generated.stl")