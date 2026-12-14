
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 50   # mm
    inner_radius = 35   # mm
    height       = 80   # mm

    # 1. Create the annular (hollow cylinder) wall by extruding the annulus sketch
    annulus = (
        cq.Workplane("XY")
        .circle(outer_radius)   # outer profile
        .circle(inner_radius)   # inner profile (creates a hole)
        .extrude(height)
    )

    # 2. Create a solid disk to close the bottom of the cylinder
    bottom_cap = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(5)             # thin solid disk, 5 mm thick
    )

    # 3. Union the two bodies together
    result = annulus.union(bottom_cap)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520675/gpt_generated.stl")