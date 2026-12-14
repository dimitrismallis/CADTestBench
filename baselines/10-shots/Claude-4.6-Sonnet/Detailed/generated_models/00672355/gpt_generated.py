
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base cylinder: diameter 0.95, height 0.475
    radius = 0.95 / 2  # 0.475

    # Create the base cylinder
    base_cylinder = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(0.475)
    )

    # On top of the cylinder, add a thin rectangular extrusion
    # Rectangle: width ~0.76, length 0.7, height 0.0275
    # Extruded to ~0.2375 height
    rect_width = 0.76
    rect_length = 0.7
    rect_height = 0.0275
    rect_extrude = 0.2375

    # The rectangle is centered on the top face of the cylinder
    # We model it as a box centered at the top of the cylinder
    # The rectangle cross-section is rect_width x rect_length
    # and it's extruded upward by rect_extrude
    # But the prompt says height of rectangle is 0.0275 and extruded to 0.2375
    # Interpreting: the cross-section is rect_width x rect_height (thin rectangle)
    # and extruded vertically (along Z) by rect_extrude
    # So the thin rectangle lies in XY plane with width=0.76, height(Y)=0.0275
    # and is extruded 0.2375 upward

    top_rect = (
        cq.Workplane("XY")
        .workplane(offset=0.475)
        .rect(rect_width, rect_height)
        .extrude(rect_extrude)
    )

    result = base_cylinder.union(top_rect)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672355/gpt_generated.stl")