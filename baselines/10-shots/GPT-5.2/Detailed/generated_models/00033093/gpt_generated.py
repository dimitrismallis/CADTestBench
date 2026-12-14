
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    L = 1.16102      # length (X)
    W = 0.0729       # width  (Y)
    H = 1.5          # height (Z)

    hole_d = 0.072899
    hole_r = hole_d / 2.0

    # Hole placement constraints (measured on the top face)
    left_hole_from_left = 0.252909
    right_hole_from_right = 0.127776
    holes_from_top = 0.595655

    # Convert edge-referenced distances to XY coordinates on a centered top face
    x_left_edge = -L / 2.0
    x_right_edge = L / 2.0
    y_top_edge = W / 2.0

    x_left_hole = x_left_edge + left_hole_from_left
    x_right_hole = x_right_edge - right_hole_from_right
    y_holes = y_top_edge - holes_from_top  # may be outside the plate if constraint exceeds width

    # Build plate, then cut two through-holes (parallel along Z)
    result = (
        cq.Workplane("XY")
        .box(L, W, H, centered=True)
        .faces(">Z").workplane()
        .pushPoints([(x_left_hole, y_holes), (x_right_hole, y_holes)])
        .hole(hole_d)  # through all by default in CadQuery
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00033093/gpt_generated.stl")