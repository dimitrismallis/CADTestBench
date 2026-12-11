
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bottom_width = 80.0   # longer base of the isosceles trapezium
    top_width = 40.0      # shorter base
    height = 30.0         # distance between the parallel sides
    length = 200.0        # "large amount" extrusion length

    # Isosceles trapezium in the XY plane (symmetric about Y axis)
    # Points ordered counter-clockwise
    pts = [
        (-bottom_width / 2, 0.0),
        ( bottom_width / 2, 0.0),
        ( top_width / 2,    height),
        (-top_width / 2,    height),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(length)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998283/gpt_generated.stl")