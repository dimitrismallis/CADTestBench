
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    pts = [
        (-0.05430806,  0.05735744),
        (-0.05430806, -0.05851911),
        (-0.04704762, -0.05851911),
        (-0.0383351,  -0.00217813),
        ( 0.00232334, -0.00217813),
        ( 0.0116167,  -0.06200412),
        ( 0.01742505, -0.06200412),
        ( 0.01452087,  0.01030982),
        (-0.02875133,  0.01030982),
        (-0.0450147,   0.05735744),
        (-0.05430806,  0.05735744),
    ]

    height = 0.1016  # meters (in whatever units you're modeling with)
    scale_factor = 7.38186180173805

    bench = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    # Scale, then rotate: -90° about X, then -90° about Z
    bench = (
        bench
        .scale(scale_factor)
        .rotate((0, 0, 0), (1, 0, 0), -90)
        .rotate((0, 0, 0), (0, 0, 1), -90)
    )

    final_result = bench
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00037135/gpt_generated.stl")