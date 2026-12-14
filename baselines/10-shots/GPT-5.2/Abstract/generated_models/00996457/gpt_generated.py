
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    R_outer = 25.0          # radius of the two main overlapping circles
    center_offset = 20.0    # distance between the two main circle centers along X
    thickness = 10.0        # extrusion height

    R_hole = 8.0            # radius of the two smaller overlapping circles (cutout)
    hole_offset = 6.0       # distance between the two hole circle centers along X

    # --- Base: two overlapping circles (a "capsule"/lens-like union) ---
    base_profile = (
        cq.Workplane("XY")
        .center(-center_offset / 2.0, 0).circle(R_outer)
        .center(center_offset, 0).circle(R_outer)  # relative move from previous center
        .reset()  # back to global origin for subsequent operations
    )

    solid = base_profile.extrude(thickness)

    # --- Cutout: two smaller overlapping circles centered around the original sketch center (origin) ---
    # These are centered at +/- hole_offset/2 about (0,0), i.e., "centered at the same point"
    cut_profile = (
        cq.Workplane("XY")
        .center(-hole_offset / 2.0, 0).circle(R_hole)
        .center(hole_offset, 0).circle(R_hole)
        .reset()
    )

    final_result = solid.cut(cut_profile.extrude(thickness))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00996457/gpt_generated.stl")