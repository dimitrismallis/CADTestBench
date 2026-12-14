
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    height = 0.26068
    outer_diameter = 1.5
    outer_radius = outer_diameter / 2  # 0.75

    # Inner diameter: outer diameter reduced by 0.013033 from both sides
    inner_diameter = outer_diameter - 2 * 0.013033  # subtract from both sides
    inner_radius = inner_diameter / 2

    # Create the ring on the XZ plane (so it can be extruded along Y-axis)
    ring = (
        cq.Workplane("XZ")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    return ring

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670279/gpt_generated.stl")