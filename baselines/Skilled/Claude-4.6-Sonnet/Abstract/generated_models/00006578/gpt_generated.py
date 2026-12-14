
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 80.0
    width  = 50.0
    height = 5.0
    hole_diameter = 5.0
    margin = 10.0  # distance from each corner to hole center

    # Create the rectangular plate with four corner holes
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height)
        .faces(">Z").workplane()
        .rect(length - 2 * margin, width - 2 * margin, forConstruction=True)
        .vertices()
        .hole(hole_diameter)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00006578/gpt_generated.stl")