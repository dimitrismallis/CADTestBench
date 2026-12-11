
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base = 0.150756       # base length of the isosceles triangle
    height = 1.5          # height from base to apex
    extrude_depth = 0.188445  # extrusion depth

    # Define the three vertices of the isosceles triangle
    # Base centered on the X axis, apex pointing up in Y
    half_base = base / 2.0

    # Vertices:
    # Bottom-left: (-half_base, 0)
    # Bottom-right: ( half_base, 0)
    # Apex:         (0, height)

    # Build the triangle profile using the Fluent API
    result = (
        cq.Workplane("XY")
        .moveTo(-half_base, 0)
        .lineTo(half_base, 0)
        .lineTo(0, height)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670466/gpt_generated.stl")