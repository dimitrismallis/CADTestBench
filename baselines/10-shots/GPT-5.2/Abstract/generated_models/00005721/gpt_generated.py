
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Define a scalene, obtuse triangle in the XY plane.
    # Points chosen so that side lengths are all different (scalene)
    # and one interior angle is > 90 degrees (obtuse).
    #
    # A(0,0), B(80,0), C(20,30)
    # Angle at C is obtuse because (A-C)·(B-C) < 0.
    pts = [(0.0, 0.0), (80.0, 0.0), (20.0, 30.0)]

    # Create a 2D triangular face (wire closed automatically by close()).
    tri = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
    )

    # If you want a 3D solid instead, extrude to a small thickness.
    thickness = 5.0
    final_result = tri.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00005721/gpt_generated.stl")