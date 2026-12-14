
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First rectangle dimensions
    length = 0.475652
    width1 = 0.049547
    height = 0.317101

    # Second rectangle dimensions
    width2 = 0.198188

    # Create the first (bottom) rectangular box
    box1 = (
        cq.Workplane("XY")
        .rect(length, width1)
        .extrude(height)
    )

    # Create the second (top) rectangular box, centered at same XY position
    # but placed on top of the first box
    box2 = (
        cq.Workplane("XY")
        .workplane(offset=height)
        .rect(length, width2)
        .extrude(height)
    )

    # Combine the two boxes
    result = box1.union(box2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00984833/gpt_generated.stl")