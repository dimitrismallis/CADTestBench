
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    cylinder_radius = 30
    cylinder_height = 20

    # Rectangle dimensions (hollow cutout)
    rect_width = 25
    rect_height = 35
    rect_depth = cylinder_height  # Full depth to make it a through-hole

    # Create the cylinder
    cylinder = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_radius)
    )

    # Cut a rectangular slot through the center of the cylinder
    result = (
        cylinder
        .faces(">Z").workplane()
        .rect(rect_width, rect_height)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00039227/gpt_generated.stl")