
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    side_len = 1.5
    height = 0.016238

    # For a regular hexagon: circumradius R = side length
    R = side_len

    pts = [(R * math.cos(2 * math.pi * i / 6), R * math.sin(2 * math.pi * i / 6)) for i in range(6)]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009823/gpt_generated.stl")