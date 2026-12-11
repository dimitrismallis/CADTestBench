
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Rectangular prism: length is twice width
    width = 20.0
    length = 2.0 * width
    height = 12.0

    # "1/4th the size of the rectangular prism" interpreted as:
    # cylinder diameter = width/4, cylinder height = height/4
    cyl_d = width / 4.0
    cyl_r = cyl_d / 2.0
    cyl_h = height / 4.0

    # Two symmetric cylinders along the length direction, centered in Y,
    # attached to the bottom face of the prism.
    # Place them symmetrically about X=0.
    x_offset = length / 4.0  # symmetric spacing

    base = cq.Workplane("XY").box(length, width, height, centered=True)

    cylinders = (
        cq.Workplane("XY")
        .pushPoints([(-x_offset, 0.0), (x_offset, 0.0)])
        .circle(cyl_r)
        .extrude(cyl_h, centered=False)  # extrude upward from XY plane
        .translate((0, 0, -height / 2.0 - cyl_h))  # move so top of cylinders meets bottom of base
    )

    final_result = base.union(cylinders)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520321/gpt_generated.stl")