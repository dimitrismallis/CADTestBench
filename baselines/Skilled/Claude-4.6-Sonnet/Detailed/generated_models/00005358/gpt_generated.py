
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.01463
    outer_diameter = 1.5
    inner_diameter = 1.45232

    outer_radius = outer_diameter / 2
    inner_radius = inner_diameter / 2

    # Create the ring by extruding an annular (ring-shaped) profile
    # Draw outer circle, then subtract inner circle to create annulus, then extrude
    ring = (
        cq.Workplane("XY")
        .circle(outer_radius)       # outer circle
        .circle(inner_radius)       # inner circle (creates a hole when extruded)
        .extrude(height)
    )

    return ring

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00005358/gpt_generated.stl")