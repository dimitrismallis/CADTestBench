
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangle dimensions
    length = 0.345   # x-direction
    width = 0.0024   # y-direction (length ≈ 1.5 * width... actually 143x, but per prompt)
    thickness = 0.0024  # marginal extrusion height (same as width for thin plate)

    # Create the base thin rectangular plate
    base = (
        cq.Workplane("XY")
        .box(length, width, thickness, centered=True)
    )

    # Rod dimensions: 0.00375 x 0.75 x 0.0075
    # Height of rod = 0.75 ≈ 3 * length (3 * 0.345 = 1.035, but per prompt spec use 0.75)
    rod_x = 0.00375
    rod_height = 0.75
    rod_z = 0.0075

    # Place rod at one corner of the base rectangle
    # Corner position (centered box): corner at (-length/2, -width/2, 0)
    # Rod centered on its own footprint, so offset by rod_x/2, rod_z/2 from corner
    corner_x = -length / 2 + rod_x / 2
    corner_y = -width / 2 + rod_z / 2
    # Rod base starts at top of base plate (thickness/2), rod extends upward
    rod_bottom_z = thickness / 2
    rod_center_z = rod_bottom_z + rod_height / 2

    rod = (
        cq.Workplane("XY")
        .center(corner_x, corner_y)
        .workplane(offset=rod_center_z)
        .box(rod_x, rod_z, rod_height, centered=True)
    )

    result = base.union(rod)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00019066/gpt_generated.stl")