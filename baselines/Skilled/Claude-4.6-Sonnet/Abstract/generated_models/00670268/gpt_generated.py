
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters for the first (large) cylinder ---
    cyl1_radius = 40.0
    cyl1_height = 160.0

    # --- Parameters for the second (smaller) cylinder ---
    cyl2_radius = cyl1_radius / 4.0        # 1/4 diameter => 1/4 radius
    cyl2_height = cyl1_height / 8.0        # 1/8 height

    # --- Parameters for the third (smallest) cylinder ---
    cyl3_radius = cyl2_radius / 2.0        # 1/2 diameter of second => 1/2 radius
    cyl3_height = cyl2_height * 2.0        # twice the height of second

    # "Slightly below center" offset for the second cylinder on the base face
    offset_y = -cyl1_radius * 0.25

    # --- Build the first cylinder centered at origin ---
    # The cylinder spans from z = -cyl1_height/2 to z = +cyl1_height/2
    result = cq.Workplane("XY").cylinder(cyl1_height, cyl1_radius)

    # --- Build the second cylinder ---
    # It protrudes from the bottom circular base (z = -cyl1_height/2),
    # extending further downward (in the -Z direction).
    # Its center on the base face is offset slightly below center (negative Y).
    cyl2_base_z = -cyl1_height / 2.0

    cyl2 = (
        cq.Workplane(cq.Plane(
            origin=(0, offset_y, cyl2_base_z - cyl2_height / 2.0),
            xDir=(1, 0, 0),
            normal=(0, 0, 1)
        ))
        .cylinder(cyl2_height, cyl2_radius)
    )

    # --- Build the third cylinder ---
    # It protrudes outward (further in -Z) from the bottom face of the second cylinder.
    cyl3_base_z = cyl2_base_z - cyl2_height

    cyl3 = (
        cq.Workplane(cq.Plane(
            origin=(0, offset_y, cyl3_base_z - cyl3_height / 2.0),
            xDir=(1, 0, 0),
            normal=(0, 0, 1)
        ))
        .cylinder(cyl3_height, cyl3_radius)
    )

    # --- Union all three cylinders ---
    final_result = result.union(cyl2).union(cyl3)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670268/gpt_generated.stl")