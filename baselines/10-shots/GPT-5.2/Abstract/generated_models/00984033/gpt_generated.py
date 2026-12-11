
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 160.0   # long
    width  = 80.0    # wide
    thickness = 6.0

    hole_d = 10.0    # much smaller than the rectangle
    edge_margin_x = 18.0  # distance from left edge to first hole center
    edge_margin_y = 15.0  # distance from top edge to hole centers
    hole_pitch = 22.0     # spacing along the rectangle length (X direction)

    # Plate centered on origin
    plate = cq.Workplane("XY").box(length, width, thickness)

    # Place 3 holes near the top-left corner, aligned along length (X)
    # Top-left corner in XY is (-length/2, +width/2)
    x0 = -length / 2 + edge_margin_x
    y0 =  width / 2 - edge_margin_y

    hole_centers = [(x0 + i * hole_pitch, y0) for i in range(3)]

    final_result = (
        plate
        .faces(">Z").workplane()
        .pushPoints(hole_centers)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00984033/gpt_generated.stl")