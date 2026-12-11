
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters
    diag_x = 60.0   # length of diagonal along X (mm)
    diag_y = 30.0   # length of diagonal along Y (mm)
    height = 12.0   # extrusion height (mm)

    # Rhombus defined by its diagonals (a kite with equal sides when diagonals are perpendicular)
    pts = [
        ( diag_x/2, 0.0),
        ( 0.0,  diag_y/2),
        (-diag_x/2, 0.0),
        ( 0.0, -diag_y/2),
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00038438/gpt_generated.stl")