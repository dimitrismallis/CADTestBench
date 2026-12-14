
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    square_side = 40.0          # side length of the square
    extrude_thickness = 5.0     # "small amount" extrusion

    # Build a 2D profile: a square plus a right triangle attached on top.
    # Square spans x,y in [-s/2, s/2]. Triangle is attached to the top edge (y = +s/2)
    # with one leg along that top edge (length s) and the other leg vertical (length s).
    s = square_side
    half = s / 2.0

    # Define the outer boundary points (counter-clockwise)
    # Square corners:
    p1 = (-half, -half)
    p2 = ( half, -half)
    p3 = ( half,  half)
    p4 = (-half,  half)
    # Triangle apex directly above the top-left corner by s (right angle at p4)
    p5 = (-half,  half + s)

    profile = (
        cq.Workplane("XY")
        .polyline([p1, p2, p3, p4, p5, p4])  # include p4 again to ensure the triangle edge is explicit
        .close()
    )

    final_result = profile.extrude(extrude_thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672359/gpt_generated.stl")