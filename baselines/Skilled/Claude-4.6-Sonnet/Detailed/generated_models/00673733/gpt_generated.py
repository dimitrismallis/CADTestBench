
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    width = 0.75
    diameter = 0.249945
    radius = diameter / 2
    translation_z = 0.125404

    # Create the first cylinder (along Z axis, so height=width, radius=radius)
    cylinder1 = (
        cq.Workplane("XY")
        .cylinder(width, radius)
    )

    # Create the second cylinder, translated by translation_z along Z axis
    cylinder2 = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(translation_z, 0, 0))
        .cylinder(width, radius)
    )

    # Subtract cylinder2 from cylinder1 to form crescent shape
    crescent = cylinder1.cut(cylinder2)

    # Translate the resulting shape by half the width in the negative Y direction
    crescent = crescent.translate((0, -width / 2, 0))

    final_result = crescent
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00673733/gpt_generated.stl")