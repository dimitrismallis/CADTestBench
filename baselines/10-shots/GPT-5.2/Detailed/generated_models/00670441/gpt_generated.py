
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Regular octagon parameters
    side = 1.00328
    n = 8
    height = 0.271665

    # For a regular n-gon: side = 2 * R * sin(pi/n)  =>  R = side / (2*sin(pi/n))
    R = side / (2.0 * math.sin(math.pi / n))

    # Create regular octagon by vertices on circumcircle
    pts = []
    for i in range(n):
        ang = 2.0 * math.pi * i / n
        pts.append((R * math.cos(ang), R * math.sin(ang)))

    solid = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    # Rotate: 22.4 deg about Z, then -90 deg about X
    solid = solid.rotate((0, 0, 0), (0, 0, 1), 22.4)
    solid = solid.rotate((0, 0, 0), (1, 0, 0), -90.0)

    # Translate to final position
    final_result = solid.translate((-0.176576, 0.0, 0.286546))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670441/gpt_generated.stl")