
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.75
    outer_diameter = 0.85714
    inner_diameter = 0.535714

    outer_radius = outer_diameter / 2
    inner_radius = inner_diameter / 2

    # Create the hollow cylinder by extruding an annular (ring) profile
    final_result = (
        cq.Workplane("XY")
        .circle(outer_radius)       # outer circle
        .circle(inner_radius)       # inner circle (creates a hole/cutout in the profile)
        .extrude(height)            # extrude to form the hollow cylinder
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00004495/gpt_generated.stl")