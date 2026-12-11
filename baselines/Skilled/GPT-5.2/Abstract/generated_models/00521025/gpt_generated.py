
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_w = 80.0   # overall rectangle width (X)
    rect_h = 40.0   # overall rectangle height (Y)
    thickness = 4.0 # slight extrusion (Z)

    # Hole is 1/8th the size of the original rectangle (area-wise):
    # Keep same aspect ratio by scaling both width and height by sqrt(1/8).
    scale = math.sqrt(1.0 / 8.0)
    hole_w = rect_w * scale
    hole_h = rect_h * scale

    # Position hole "close to the bottom" (negative Y), centered horizontally (X=0)
    bottom_margin = 4.0  # distance from outer bottom edge to hole bottom
    hole_center_y = -rect_h / 2.0 + bottom_margin + hole_h / 2.0

    # --- Model ---
    base = cq.Workplane("XY").rect(rect_w, rect_h).extrude(thickness)

    final_result = (
        base
        .faces(">Z").workplane()
        .center(0, hole_center_y)
        .rect(hole_w, hole_h)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521025/gpt_generated.stl")