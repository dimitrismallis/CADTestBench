
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Trapezoid Parameters ---
    bottom_width = 80.0   # longer base
    top_width    = 50.0   # shorter base (parallel to bottom)
    height       = 40.0   # perpendicular height
    thickness    =  5.0   # extrusion thickness

    # Half-widths for symmetry
    b = bottom_width / 2.0
    t = top_width    / 2.0
    h = height

    # Vertices of the isosceles trapezoid (centered on origin in XY plane)
    # Bottom base at y = -h/2, top base at y = +h/2
    bottom_left  = (-b, -h / 2.0)
    bottom_right = ( b, -h / 2.0)
    top_right    = ( t,  h / 2.0)
    top_left     = (-t,  h / 2.0)

    # Build the 2D profile by drawing the outline
    trapezoid = (
        cq.Workplane("XY")
        .moveTo(*bottom_left)
        .lineTo(*bottom_right)
        .lineTo(*top_right)
        .lineTo(*top_left)
        .close()
        .extrude(thickness)
    )

    return trapezoid

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520570/gpt_generated.stl")