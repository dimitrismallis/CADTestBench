
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    width = 0.75
    diameter = 0.249945
    radius = diameter / 2
    translation_z = 0.125404

    # First cylinder
    cyl1 = (
        cq.Workplane("XZ")
        .circle(radius)
        .extrude(width)
    )

    # Second cylinder translated by translation_z along Z-axis
    cyl2 = (
        cq.Workplane("XZ")
        .workplane(offset=0)
        .center(0, translation_z)
        .circle(radius)
        .extrude(width)
    )

    # Subtract second cylinder from first to form crescent shape
    crescent = cyl1.cut(cyl2)

    # Translate the resulting shape by half the width in the negative Y direction
    crescent = crescent.translate((0, -width / 2, 0))

    return crescent

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00673733/gpt_generated.stl")