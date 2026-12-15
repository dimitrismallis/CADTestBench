
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 120.0   # prism length (X)
    width  = 30.0    # prism width  (Y)
    height = 20.0    # prism height (Z)

    # Semi-cylindrical cut running along the full length
    cut_radius = 8.0
    cut_depth  = cut_radius  # semicircle depth equals radius

    # --- Base solid: long rectangular prism ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Cut: semi-cylinder along the length (X direction) ---
    # Create a cylinder whose axis is along X, then cut only the half that intersects the top.
    semi_cyl_cut = (
        cq.Workplane("YZ")
        .center(0, height / 2.0)                 # place cylinder center on the top face plane (Z = +height/2)
        .cylinder(length + 2.0, cut_radius,      # +2 to guarantee full cut through ends
                  direct=(1, 0, 0), angle=360)
    )

    final_result = base.cut(semi_cyl_cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00006892/gpt_generated.stl")