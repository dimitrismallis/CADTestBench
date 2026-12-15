
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.0
    width = 0.75
    height = 0.75

    cyl_outer_d = 0.5
    cyl_outer_r = cyl_outer_d / 2.0

    # Choose a reasonable wall thickness for the "hollow cylinder"
    wall_thickness = 0.05
    cyl_inner_r = max(0.0, cyl_outer_r - wall_thickness)

    # --- Base rectangular prism (extruded rectangle) ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Hollow cylinder centered on the rectangle, same height as base ---
    # Create a tube and union it to the base
    tube = (
        cq.Workplane("XY")
        .circle(cyl_outer_r)
        .circle(cyl_inner_r)
        .extrude(height)
    )

    final_result = base.union(tube)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521895/gpt_generated.stl")