import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters for the L-bracket
    long_leg = 80      # length of long leg (horizontal)
    short_leg = 40     # length of short leg (vertical)
    thickness = 8      # width of each leg
    depth = 20         # extrusion depth

    # Draw an L shape as a single closed polyline
    pts = [
        (0, 0),
        (long_leg, 0),
        (long_leg, thickness),
        (thickness, thickness),
        (thickness, short_leg),
        (0, short_leg),
        (0, 0)
    ]
    l_shape = cq.Workplane("XY").polyline(pts).close().extrude(depth)
    return l_shape

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672291/gpt_generated.stl')