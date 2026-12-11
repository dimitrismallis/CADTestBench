
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 140.0          # overall length of the brace
    width = 30.0            # overall width (also sets end radius)
    thickness = 4.0         # plate thickness

    end_radius = width / 2.0

    hole_d = 6.0
    hole_offset_from_end_center = 12.0  # distance from each semicircle center toward the middle

    # --- Base "capsule" profile (rectangle with semicircular ends) ---
    base = (
        cq.Workplane("XY")
        .slot2D(length, width)   # creates a capsule/slot profile
        .extrude(thickness)
    )

    # Centers of the semicircular ends lie at +/- (length/2 - radius) along X
    end_center_x = (length / 2.0) - end_radius

    # Place holes near each end, slightly inboard from the semicircle centers
    hole_pts = [
        (-end_center_x + hole_offset_from_end_center, 0.0),
        ( end_center_x - hole_offset_from_end_center, 0.0),
    ]

    result = (
        base
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00032961/gpt_generated.stl")