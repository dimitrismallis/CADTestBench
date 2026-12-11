
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    r_big = 0.489821
    r_small = 0.319623
    center_offset_x = 0.260308  # distance between circle centers along X
    height = 0.006808

    # Centers are symmetric about origin: +/- offset/2
    cx = center_offset_x / 2.0
    centers = [(-cx, 0.0), (cx, 0.0)]

    # Build 2D profile: union of two big circles, minus union of two small circles
    wp = cq.Workplane("XY")

    outer = wp.pushPoints(centers).circle(r_big)
    inner = wp.pushPoints(centers).circle(r_small)

    # Create a face from the outer circles, then cut the inner circles, then extrude
    final_result = (
        outer
        .combine()                 # union overlapping outer circles into one wire/face
        .cut(inner.combine())      # subtract the overlapping inner circles (holes)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00996457/gpt_generated.stl")