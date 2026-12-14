
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Given dimensions
    height = 0.103604
    length = 0.725228

    # Vertex coordinates (in XY), in the order provided
    pts = [
        (0.0, 0.0),
        (length, 0.0),
        (0.932436, length/4.0 + 0.0155),
        (1.05676, length/2.0),
        (0.932436, length - (length/4.0 + 0.0155)),
        (length, length),
        (0.0, length),
    ]

    # Create the 2D profile and extrude
    solid = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    # Orient/position:
    # - rotate so the extrusion axis is along X (instead of Z): rotate about Y by +90deg
    # - then translate so the minimum corner lies at the origin (optional but common "proper orientation")
    oriented = solid.rotate((0, 0, 0), (0, 1, 0), 90)

    bb = oriented.val().BoundingBox()
    final_result = oriented.translate((-bb.xmin, -bb.ymin, -bb.zmin))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00039777/gpt_generated.stl")