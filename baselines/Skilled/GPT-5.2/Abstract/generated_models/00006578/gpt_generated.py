
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 80.0   # X size of rectangle
    width  = 50.0   # Y size of rectangle
    thickness = 6.0

    hole_d = 4.0
    edge_margin_x = 8.0  # distance from left/right edges to hole centers
    edge_margin_y = 8.0  # distance from front/back edges to hole centers

    # --- Base plate ---
    plate = cq.Workplane("XY").box(length, width, thickness, centered=True)

    # --- Four corner holes (near each corner) ---
    hole_rect_x = length - 2 * edge_margin_x
    hole_rect_y = width  - 2 * edge_margin_y

    final_result = (
        plate
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(hole_rect_x, hole_rect_y, forConstruction=True)
        .vertices()
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00006578/gpt_generated.stl")