
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_length = 0.75
    step_width = 0.5
    step_height = 0.5
    step_reduction = 0.25
    extrude_depth = 0.25

    # Build the staircase profile as a closed 2D polygon
    # The profile is drawn in the XY plane (side view)
    # Three steps, each step reduces length by step_reduction
    # Each step has height = step_width (0.5 units tall in profile)
    
    # Step heights (each step is 0.5 units tall in the profile)
    h1 = step_width       # height of step 1 = 0.5
    h2 = step_width       # height of step 2 = 0.5
    h3 = step_width       # height of step 3 = 0.5

    # Lengths
    l1 = base_length                    # 0.75
    l2 = base_length - step_reduction   # 0.50
    l3 = base_length - 2*step_reduction # 0.25

    # Build the closed profile polygon
    # Starting from bottom-left corner (0, 0), going clockwise:
    # Bottom of step 1: from (0,0) to (l1, 0)
    # Right side of step 1: from (l1, 0) to (l1, h1)
    # Step up to step 2: from (l1, h1) to (l2, h1)
    # Right side of step 2: from (l2, h1) to (l2, h1+h2)
    # Step up to step 3: from (l2, h1+h2) to (l3, h1+h2)
    # Right side of step 3: from (l3, h1+h2) to (l3, h1+h2+h3)
    # Top of step 3: from (l3, h1+h2+h3) to (0, h1+h2+h3)
    # Left side: from (0, h1+h2+h3) to (0, 0)

    pts = [
        (0, 0),
        (l1, 0),
        (l1, h1),
        (l2, h1),
        (l2, h1 + h2),
        (l3, h1 + h2),
        (l3, h1 + h2 + h3),
        (0, h1 + h2 + h3),
    ]

    # Create the profile and extrude
    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    # Translate to the specified position
    result = result.translate((0.375, -0.25, -0.020659))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00682075/gpt_generated.stl")