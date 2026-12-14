
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Large diameter, short height cylinder with a small center hole
    large_diameter = 100  # mm - very large diameter
    height = 15           # mm - short height
    hole_diameter = 10    # mm - small center cutout

    result = (
        cq.Workplane("XY")
        .cylinder(height, large_diameter / 2)
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00009044/gpt_generated.stl")