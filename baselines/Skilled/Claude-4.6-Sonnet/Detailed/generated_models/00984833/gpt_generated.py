
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.475652
    width1 = 0.049547   # narrow width (bottom tier)
    width2 = 0.198188   # wider width (top tier)
    height = 0.317101

    # Create the first (bottom) rectangle - narrow width
    base = (
        cq.Workplane("XY")
        .rect(length, width1)
        .extrude(height)
    )

    # Create the second (top) rectangle - wider width
    # Centered at the same XY position, placed on top of the first
    top = (
        cq.Workplane("XY")
        .rect(length, width2)
        .extrude(height)
        .translate((0, 0, height))
    )

    # Combine both tiers into a single object
    final_result = base.union(top)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00984833/gpt_generated.stl")