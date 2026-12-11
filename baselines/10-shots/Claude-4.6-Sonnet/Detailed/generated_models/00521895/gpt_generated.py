
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.0
    width = 0.75
    height = 0.75
    cylinder_diameter = 0.5
    cylinder_radius = cylinder_diameter / 2

    # Create the rectangular prism
    box = cq.Workplane("XY").box(length, width, height)

    # Create a hollow cylinder (through-hole) centered in the rectangle
    result = (
        box
        .faces(">Z").workplane()
        .hole(cylinder_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00521895/gpt_generated.stl")