
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the vertices of a long isosceles triangle
    # Base width: 20mm, Height (length): 100mm
    base_width = 20
    height = 100

    # Vertices: apex at top, base at bottom
    apex = (0, height / 2)
    base_left = (-base_width / 2, -height / 2)
    base_right = (base_width / 2, -height / 2)

    # Create the isosceles triangle and extrude it
    result = (
        cq.Workplane("XY")
        .moveTo(*apex)
        .lineTo(*base_left)
        .lineTo(*base_right)
        .close()
        .extrude(10)  # Extrude 10mm in the Z direction
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520453/gpt_generated.stl")