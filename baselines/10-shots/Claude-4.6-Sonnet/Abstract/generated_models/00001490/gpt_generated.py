
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_diameter = 100  # mm - large diameter
    height = 30           # mm - shorter than diameter
    hole_diameter = 10    # mm - small central cutout

    result = (
        cq.Workplane("XY")
        .cylinder(height, outer_diameter / 2)
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00001490/gpt_generated.stl")