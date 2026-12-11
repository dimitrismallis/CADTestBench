
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Trapezoid dimensions (in given units)
    base_len = 1.49593
    top_len = 0.910569
    trap_h = 0.382114
    x_shift = 0.026423
    width = 0.589754  # extrusion distance (prism width)

    # Define a centered trapezoid in the XY plane, then shift it in +X
    # Bottom edge at y = -trap_h/2, top edge at y = +trap_h/2
    pts = [
        (-base_len / 2.0, -trap_h / 2.0),
        ( base_len / 2.0, -trap_h / 2.0),
        ( top_len  / 2.0,  trap_h / 2.0),
        (-top_len  / 2.0,  trap_h / 2.0),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts).close()
        .translate((x_shift, 0, 0))
        .extrude(width)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00675952/gpt_generated.stl")