
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First cylinder: large and long
    cyl1_radius = 40
    cyl1_height = 120

    # Second cylinder: 1/8th height, 1/4th diameter of first
    cyl2_radius = cyl1_radius / 4       # = 10
    cyl2_height = cyl1_height / 8       # = 15

    # Third cylinder: twice height, 1/2 diameter of second
    cyl3_radius = cyl2_radius / 2       # = 5
    cyl3_height = cyl2_height * 2       # = 30

    # Offset for "slightly below center" on the circular base
    offset_y = -cyl1_radius / 4        # slightly below center

    # Build the first (main) cylinder centered at origin
    main_cyl = (
        cq.Workplane("XY")
        .cylinder(cyl1_height, cyl1_radius)
    )

    # The top face of main cylinder is at z = cyl1_height / 2
    top_z = cyl1_height / 2

    # Second cylinder protrudes from the top face, offset slightly below center
    second_cyl = (
        cq.Workplane("XY")
        .workplane(offset=top_z)
        .center(0, offset_y)
        .circle(cyl2_radius)
        .extrude(cyl2_height)
    )

    # Third cylinder protrudes from the top of the second cylinder, concentric with it
    third_cyl_base_z = top_z + cyl2_height
    third_cyl = (
        cq.Workplane("XY")
        .workplane(offset=third_cyl_base_z)
        .center(0, offset_y)
        .circle(cyl3_radius)
        .extrude(cyl3_height)
    )

    # Combine all three cylinders
    result = main_cyl.union(second_cyl).union(third_cyl)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670268/gpt_generated.stl")