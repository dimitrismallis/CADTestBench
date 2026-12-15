
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    square_size = 100.0      # large square side length in X and Y
    thickness = 20.0         # extrusion distance
    side_frac = 1.0 / 5.0    # side rectangles are ~1/5 the square width
    side_w = square_size * side_frac

    # Main square: extrude in +Z
    main = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(thickness)  # +Z
    )

    # Two side rectangles: same Y length as square, attached left/right, extrude in -Z
    # Place their centers at +/- (square_size/2 + side_w/2) so they touch the square.
    side_centers = [-(square_size / 2.0 + side_w / 2.0), (square_size / 2.0 + side_w / 2.0)]

    sides = (
        cq.Workplane("XY")
        .pushPoints([(x, 0.0) for x in side_centers])
        .rect(side_w, square_size)
        .extrude(-thickness)  # -Z (opposite direction)
    )

    final_result = main.union(sides)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520130/gpt_generated.stl")