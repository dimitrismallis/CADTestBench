
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Long isosceles triangle parameters (mm)
    base_length = 200.0   # long base
    height = 40.0         # triangle height (apex centered over base)
    thickness = 10.0      # extrusion thickness in +Z

    # Define an isosceles triangle in the XY plane:
    # Base endpoints at (-base/2, 0) and (base/2, 0), apex at (0, height)
    pts = [
        (-base_length / 2.0, 0.0),
        ( base_length / 2.0, 0.0),
        (0.0, height),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520453/gpt_generated.stl")