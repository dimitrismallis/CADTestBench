
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    cyl_height = 0.468766
    cyl_diameter = 1.31858
    cyl_radius = cyl_diameter / 2

    # Rectangular prism dimensions
    prism_length = 1.5
    prism_width = 0.1875
    prism_height = 0.075

    # Create the cylinder centered at origin, extending from 0 to cyl_height
    cylinder = (
        cq.Workplane("XY")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Create the rectangular prism centered at (0, 0) in XY,
    # positioned on top of the cylinder
    prism = (
        cq.Workplane("XY")
        .workplane(offset=cyl_height)
        .box(prism_length, prism_width, prism_height, centered=(True, True, False))
    )

    # Combine the cylinder and the rectangular prism
    result = cylinder.union(prism)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00019015/gpt_generated.stl")