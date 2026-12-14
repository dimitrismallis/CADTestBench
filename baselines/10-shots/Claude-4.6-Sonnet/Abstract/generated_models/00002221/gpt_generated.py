
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 80  # long dimension
    width = 30   # short dimension
    thickness = 5  # thin extrusion height

    # Horizontal rectangle (floor) - lies flat on XY plane
    floor = (
        cq.Workplane("XY")
        .box(length, width, thickness, centered=[True, True, False])
    )

    # Vertical rectangle (wall) - stands upright, connected along the back edge of the floor
    # The wall shares the elongated edge with the floor
    # Position it so its bottom edge aligns with the back edge of the floor
    # Floor back edge is at y = width/2
    # Wall extends upward from z = 0 to z = width, at y = width/2 - thickness/2
    wall = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, width/2 - thickness/2, width/2),
                     rotate=cq.Vector(90, 0, 0))
        .box(length, width, thickness, centered=[True, True, False])
    )

    result = floor.union(wall)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00002221/gpt_generated.stl")