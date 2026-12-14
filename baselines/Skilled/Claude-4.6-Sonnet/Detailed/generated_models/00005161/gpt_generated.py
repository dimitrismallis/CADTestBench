
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cyl1_diameter = 0.38527
    cyl1_radius   = cyl1_diameter / 2
    cyl1_height   = 0.256849

    cyl2_diameter = 0.256849
    cyl2_radius   = cyl2_diameter / 2
    cyl2_height   = 0.493151

    # Create the first (larger, shorter) cylinder centered at origin on XY plane.
    # It extends from z=0 to z=cyl1_height (centered=False in Z, centered in XY).
    cyl1 = (
        cq.Workplane("XY")
        .cylinder(cyl1_height, cyl1_radius, centered=(True, True, False))
    )

    # Create the second (smaller, taller) cylinder.
    # It is connected to the center of the first cylinder's BASE (z=0),
    # so it extends downward from z=0 to z=-cyl2_height.
    cyl2 = (
        cq.Workplane("XY")
        .cylinder(cyl2_height, cyl2_radius, centered=(True, True, False))
        .translate((0, 0, -cyl2_height))
    )

    # Combine both cylinders into a single compound/union
    final_result = cyl1.union(cyl2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00005161/gpt_generated.stl")