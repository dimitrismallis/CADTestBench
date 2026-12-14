
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Rhombus dimensions
    length = 0.375
    width = 0.11438
    height = 0.75

    # Define a rhombus centered at the origin with diagonals = length and width
    # Vertices: (±length/2, 0) and (0, ±width/2)
    pts = [
        ( length / 2.0, 0.0),
        ( 0.0,          width / 2.0),
        (-length / 2.0, 0.0),
        ( 0.0,         -width / 2.0),
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00038438/gpt_generated.stl")