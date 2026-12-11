
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define square size
    side = 40.0
    extrude_depth = 20.0
    half = side / 2.0

    # Build the combined profile: square + semicircle on top
    # Square vertices (bottom-left going clockwise):
    # (-half, -half) -> (half, -half) -> (half, half) -> (-half, half)
    # Semicircle on top: center at (0, half), radius = half
    # Arc goes from (-half, half) over the top to (half, half)

    result = (
        cq.Workplane("XY")
        .moveTo(-half, -half)
        .lineTo( half, -half)
        .lineTo( half,  half)
        .threePointArc((0, half + half), (-half, half))  # semicircle arc
        .lineTo(-half, -half)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00984488/gpt_generated.stl")