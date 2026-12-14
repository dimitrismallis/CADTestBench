
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    r_outer = 0.489821
    r_inner = 0.319623
    x_offset = 0.260308
    height = 0.006808

    # Circle center locations (symmetric about origin)
    x1 = -x_offset / 2.0
    x2 =  x_offset / 2.0

    # Build the outer "two overlapping circles" profile (union),
    # then subtract the inner overlapping circles (union) as cutouts.
    outer = (
        cq.Workplane("XY")
        .center(x1, 0).circle(r_outer)
        .center(x2, 0).circle(r_outer)
        .combine()  # union the two outer circles into one region
    )

    inner = (
        cq.Workplane("XY")
        .center(x1, 0).circle(r_inner)
        .center(x2, 0).circle(r_inner)
        .combine()  # union the two inner circles into one region
    )

    final_result = outer.cut(inner).extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00996457/gpt_generated.stl")