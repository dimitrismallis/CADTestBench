
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    length = 1.5
    width = 0.40625
    height = 0.023438

    hole_d = 0.046875

    side_padding = 0.048699
    width_padding = 0.039062
    left_padding = 0.242188
    right_padding = 0.242228

    # --- Base solid (extruded rectangle) ---
    # Create centered on origin, then later translate so bottom is at Z=0
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Hole positions (triangular formation) ---
    # Coordinate system: rectangle centered at (0,0) in XY
    x_min = -length / 2.0
    x_max =  length / 2.0
    y_min = -width / 2.0
    y_max =  width / 2.0

    # One hole centered along width near one end (use left end)
    x_left = x_min + left_padding
    y_center = 0.0

    # Two holes near the opposite end (right end), symmetric in Y
    x_right = x_max - right_padding
    y_top = y_max - width_padding
    y_bot = y_min + width_padding

    hole_pts = [
        (x_left, y_center),
        (x_right, y_top),
        (x_right, y_bot),
    ]

    # --- Cut holes through the plate ---
    result = (
        base.faces(">Z")
        .workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    # --- Translate so base lies on Z=0 (move up by half the height) ---
    result = result.translate((0, 0, height / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00996473/gpt_generated.stl")