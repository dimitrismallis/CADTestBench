
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_diameter = 1.5
    subtract_val = 0.203459
    inner_diameter = outer_diameter - 2 * subtract_val  # = 1.093082
    height = 0.00656

    outer_radius = outer_diameter / 2.0  # 0.75
    inner_radius = inner_diameter / 2.0  # 0.546541

    # Create the ring extruded along the X-axis
    # Use the YZ plane so extrusion goes in the X direction
    # Draw annular cross-section on YZ plane, then extrude along X
    result = (
        cq.Workplane("YZ")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # After extrusion along X, the ring goes from x=0 to x=height
    # We need to translate it so the center aligns with x = height/2
    # The extrude already starts at x=0 and ends at x=height,
    # so center is at x = height/2 — which is already the midpoint.
    # To center it at x=0 (midpoint of height), translate by -height/2
    result = result.translate((-height / 2.0, 0, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00680715/gpt_generated.stl")