
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Triangle dimensions
    base = 0.95149
    height = 0.15482
    extrude_depth = 0.11183

    # Define the isosceles triangle vertices
    # Base centered at origin along X axis, apex pointing in +Y direction
    half_base = base / 2.0

    # Three vertices of the isosceles triangle:
    # Bottom-left, Bottom-right, Apex (top center)
    p1 = (-half_base, 0)
    p2 = ( half_base, 0)
    p3 = (0, height)

    # Build the triangle profile using the Fluent API
    result = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520453/gpt_generated.stl")