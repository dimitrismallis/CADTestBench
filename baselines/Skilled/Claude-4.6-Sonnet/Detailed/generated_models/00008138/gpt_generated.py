
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.75
    outer_diameter = 0.07812
    inner_diameter = 0.046741

    outer_radius = outer_diameter / 2
    inner_radius = inner_diameter / 2

    # Create the hollow cylinder (tube) by extruding an annular profile
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)       # outer circle
        .circle(inner_radius)       # inner circle (creates annular region)
        .extrude(height)
        .translate((0, 0, height / 2))  # center vertically along Z
    )

    return hollow_cylinder

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00008138/gpt_generated.stl")