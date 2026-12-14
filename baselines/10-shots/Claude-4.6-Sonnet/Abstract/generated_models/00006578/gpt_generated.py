
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    width = 100
    height = 60
    thickness = 5

    # Hole parameters
    hole_diameter = 6
    margin = 10  # distance from edges to hole centers

    result = (
        cq.Workplane("XY")
        .box(width, height, thickness)
        .faces(">Z").workplane()
        .rect(width - 2 * margin, height - 2 * margin, forConstruction=True)
        .vertices()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00006578/gpt_generated.stl")