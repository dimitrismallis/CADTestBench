
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    cyl_height = 0.325804
    cyl_diam = 0.651607
    cyl_rad = cyl_diam / 2.0

    block_width = 0.201998   # narrow (tangential direction around the cylinder)
    block_height = 0.065161  # very short (Z)
    block_length = 0.839006  # longer than cylinder diameter (radial/outward direction)

    # Placement tweaks
    # Slightly raise the block above the top surface
    z_raise = 0.01 * cyl_height  # small margin
    z_center = cyl_height / 2.0 + block_height / 2.0 + z_raise

    # Make the block start at the cylinder's curved surface and extend outward.
    # Its radial (X) center is located half the block length outside the cylinder radius.
    x_center = cyl_rad + block_length / 2.0

    # Keep it centered on the cylinder in Y (i.e., "top, center" of that sector)
    y_center = 0.0

    cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_rad)

    # Rectangular block oriented so:
    # - X = outward direction from the cylinder side (radial)
    # - Y = narrow width direction
    # - Z = height
    block = (
        cq.Workplane("XY")
        .center(x_center, y_center)
        .box(block_length, block_width, block_height, centered=True)
        .translate((0, 0, z_center))
    )

    final_result = cylinder.union(block)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00689273/gpt_generated.stl")