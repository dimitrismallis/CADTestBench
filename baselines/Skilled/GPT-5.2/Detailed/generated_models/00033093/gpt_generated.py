
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.16102   # X
    width  = 0.0729    # Y
    height = 1.5       # Z

    hole_d = 0.072899
    hole_r = hole_d / 2.0

    # Hole placement constraints from edges/top (assuming plate is centered at origin)
    left_from_left_edge  = 0.252909
    right_from_right_edge = 0.127776
    from_top = 0.595655  # distance down from top face

    # Convert edge-based distances to coordinates on the top face workplane
    x_left_edge = -length / 2.0
    x_right_edge = length / 2.0

    x_left_hole = x_left_edge + left_from_left_edge
    x_right_hole = x_right_edge - right_from_right_edge

    # "Slightly offset from the rectangle's centerline" -> offset in Y, symmetric
    # (Not specified numerically; choose a small offset that keeps holes inside the narrow width)
    y_offset = 0.015
    y_left_hole = -y_offset
    y_right_hole = y_offset

    # Z location: holes start on the top face and go down through the part
    z_hole_plane = (height / 2.0) - from_top  # workplane offset from top face

    # --- Build plate ---
    plate = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Cut holes (parallel, through all, from an offset workplane below the top face) ---
    final_result = (
        plate
        .faces(">Z").workplane(offset=-from_top)
        .pushPoints([(x_left_hole, y_left_hole), (x_right_hole, y_right_hole)])
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00033093/gpt_generated.stl")