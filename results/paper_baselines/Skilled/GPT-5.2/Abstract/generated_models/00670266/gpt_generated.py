
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    w = 60.0          # overall width (X)
    h = 35.0          # overall height (Y)
    t = 3.0           # thickness (Z)
    top_r = 8.0       # radius for rounding the two top corners
    hole_d = 6.0      # cutout diameter
    hole_drop = 7.0   # distance down from the top edge to hole center

    # --- Base tag profile: rectangle with rounded top corners ---
    # Build a rectangle, then fillet only the two top vertices (y = +h/2).
    tag = (
        cq.Workplane("XY")
        .rect(w, h)
        .vertices(">Y")          # selects the two vertices at maximum Y (top corners)
        .fillet(top_r)
        .extrude(t)
    )

    # --- Circular cutout slightly below the top edge, centered in X ---
    tag = (
        tag
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .center(0, h/2 - hole_drop)
        .hole(hole_d)
    )

    final_result = tag
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670266/gpt_generated.stl")