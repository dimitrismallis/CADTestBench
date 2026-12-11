
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    r = 15.0          # radius of each circle
    offset = 18.0     # center-to-center offset so they overlap (must be < 2*r)
    height = 25.0     # extrusion height

    # Create two overlapping circles in one sketch (union), then extrude
    final_result = (
        cq.Workplane("XY")
        .circle(r)
        .center(offset, 0).circle(r)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00671938/gpt_generated.stl")