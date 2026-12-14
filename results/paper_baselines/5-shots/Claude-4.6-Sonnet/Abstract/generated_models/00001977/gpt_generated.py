
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define an equilateral triangle with side length 60mm
    side = 60.0
    height = side * math.sqrt(3) / 2

    # Vertices of the equilateral triangle centered at origin
    v1 = (0, 2 * height / 3)          # Top vertex
    v2 = (-side / 2, -height / 3)     # Bottom-left vertex
    v3 = (side / 2, -height / 3)      # Bottom-right vertex

    # Create the triangle and extrude it by 20mm
    result = (
        cq.Workplane("XY")
        .moveTo(*v1)
        .lineTo(*v2)
        .lineTo(*v3)
        .close()
        .extrude(20)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00001977/gpt_generated.stl")