
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Rectangular prism: length = 2 * width
    width = 20.0
    length = 2.0 * width
    height = 12.0

    # Cylinders: "1/4th the size of the rectangular prism"
    # Interpreted as 1/4 of the prism height for cylinder height,
    # and 1/4 of the prism width for cylinder diameter.
    cyl_diam = width / 4.0
    cyl_rad = cyl_diam / 2.0
    cyl_height = height / 4.0

    # Place two symmetric cylinders on the bottom face, centered in X,
    # separated along Y, and extruded downward from the bottom.
    y_offset = width / 4.0  # symmetric spacing

    # --- Base brick ---
    brick = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Two bottom cylinders (parallel to each other, same axis: Z) ---
    cylinders = (
        cq.Workplane("XY")
        .workplane(offset=-height / 2.0)  # bottom face plane
        .pushPoints([(0.0, -y_offset), (0.0, y_offset)])
        .circle(cyl_rad)
        .extrude(-cyl_height)  # downward from the bottom
    )

    final_result = brick.union(cylinders)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520321/gpt_generated.stl")