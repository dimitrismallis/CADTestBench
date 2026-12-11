
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.75
    width = 0.75
    height = 0.1875

    # Define an L-shape as a square with the top-right quadrant removed.
    # Leg thickness chosen as half of length/width (common simple L profile).
    t = 0.375  # leg thickness

    l_profile = (
        cq.Workplane("XY")
        .rect(length, width)  # outer boundary, centered at origin
        .rect(length - t, width - t, forConstruction=False)  # inner cut region size
    )

    # Cut out the inner rectangle, positioned to remove the top-right area
    # Move the cut rectangle to the +X,+Y corner region.
    l_shape = (
        cq.Workplane("XY")
        .rect(length, width)
        .moveTo(t/2, t/2)  # shift so the cut is biased to +X,+Y
        .rect(length - t, width - t)
        .cutThruAll()
    )

    # The above cutThruAll needs a solid; instead, build as 2D then extrude with a subtract.
    # Rebuild robustly using two rectangles unioned:
    final_result = (
        cq.Workplane("XY")
        .rect(length, t).extrude(height)                 # horizontal leg
        .union(cq.Workplane("XY").rect(t, width).extrude(height))  # vertical leg
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520150/gpt_generated.stl")