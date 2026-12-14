
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.5
    width = 0.40625
    height = 0.023438

    hole_d = 0.046875

    side_pad = 0.048699
    width_pad = 0.039062
    left_pad = 0.242188
    right_pad = 0.242228

    # --- Base solid (centered on XY, symmetric about Z=0 by default) ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Hole locations (triangular pattern) ---
    # Coordinate system: rectangle centered at (0,0) in XY.
    # X spans [-length/2, +length/2], Y spans [-width/2, +width/2]
    x_left_end = -length / 2.0
    x_right_end = length / 2.0
    y_top = width / 2.0
    y_bot = -width / 2.0

    # One hole centered along width near the left end
    p1 = (x_left_end + left_pad, 0.0)

    # Two holes near the right end, symmetric in Y, padded from top/bottom edges
    # Use width padding from each width edge:
    y_off = y_top - width_pad
    p2 = (x_right_end - right_pad, +y_off)
    p3 = (x_right_end - right_pad, -y_off)

    # (side_pad is provided; apply it as an additional inward shift from the right end
    # for the two-hole side if desired. Here we incorporate it by moving the right-side
    # holes further left by side_pad.)
    p2 = (p2[0] - side_pad, p2[1])
    p3 = (p3[0] - side_pad, p3[1])

    # --- Cut holes through the part ---
    part = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([p1, p2, p3])
        .hole(hole_d)
    )

    # --- Translate so the base sits on Z=0 (move up by half the height) ---
    final_result = part.translate((0, 0, height / 2.0))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00996473/gpt_generated.stl")