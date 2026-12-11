
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    R_outer = 20.0          # radius of the two main overlapping circles
    outer_offset = 12.0     # center-to-center offset between the two main circles (along X)

    R_inner = 8.0           # radius of the two smaller overlapping circles (hole)
    inner_offset = 5.0      # center-to-center offset between the two inner circles (along X)

    thickness = 10.0        # extrusion thickness

    # --- Build 2D profile: union of two outer circles, minus union of two inner circles ---
    # Outer "peanut" shape
    base = (
        cq.Workplane("XY")
        .center(-outer_offset / 2.0, 0).circle(R_outer)
        .center(outer_offset, 0).circle(R_outer)  # relative move from previous center
        .union()
    )

    # Inner overlapping circles (hole), centered at the same overall point (origin)
    hole_profile = (
        cq.Workplane("XY")
        .center(-inner_offset / 2.0, 0).circle(R_inner)
        .center(inner_offset, 0).circle(R_inner)  # relative move
        .union()
    )

    # Cut the hole profile from the base profile, then extrude
    final_result = base.cut(hole_profile).extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00996457/gpt_generated.stl")