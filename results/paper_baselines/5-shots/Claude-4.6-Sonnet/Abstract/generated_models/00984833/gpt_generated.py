
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the first (bottom) rectangle
    length = 100
    width1 = 60
    height = 20

    # Dimensions for the second (top) rectangle
    width2 = 40  # slightly smaller width, same length

    # Create the bottom tier
    bottom = (
        cq.Workplane("XY")
        .rect(length, width1)
        .extrude(height)
    )

    # Create the top tier, starting from the top face of the bottom tier
    top = (
        cq.Workplane("XY")
        .workplane(offset=height)
        .rect(length, width2)
        .extrude(height)
    )

    # Combine the two tiers
    result = bottom.union(top)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00984833/gpt_generated.stl")