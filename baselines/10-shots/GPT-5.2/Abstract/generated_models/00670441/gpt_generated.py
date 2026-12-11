
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Regular octagon parameters
    side_len = 20.0      # mm
    height = 10.0        # mm extrusion height

    n = 8
    # For a regular n-gon: side = 2*R*sin(pi/n)  =>  R = side/(2*sin(pi/n))
    R = side_len / (2.0 * math.sin(math.pi / n))

    # Create octagon vertices (counter-clockwise)
    pts = [
        (R * math.cos(2.0 * math.pi * i / n), R * math.sin(2.0 * math.pi * i / n))
        for i in range(n)
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670441/gpt_generated.stl")