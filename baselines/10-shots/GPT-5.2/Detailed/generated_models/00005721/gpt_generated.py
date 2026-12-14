
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    length = 1.5
    width = 0.73113
    depth = 0.00472

    # Create an obtuse scalene triangle in the XY plane.
    # Place the obtuse vertex "up" (+Y). Use a non-symmetric base to ensure scalene.
    # Base endpoints on y = -width/2, apex on y = +width/2.
    A = (-length / 2.0, -width / 2.0)   # left base
    B = ( length / 2.0, -width / 2.0)   # right base
    C = (-0.15 * length,  width / 2.0)  # apex shifted to make it scalene and obtuse

    tri = (
        cq.Workplane("XY")
        .polyline([A, B, C])
        .close()
        .extrude(depth, both=True)  # centered about the XY plane (centered solid)
    )

    final_result = tri
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00005721/gpt_generated.stl")