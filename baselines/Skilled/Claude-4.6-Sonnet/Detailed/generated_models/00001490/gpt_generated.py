
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_height = 0.48649
    cylinder_radius = 0.75
    cutout_diameter = 0.243243243243244
    cutout_radius = cutout_diameter / 2

    # Create the main cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_radius)
        .faces(">Z")
        .workplane()
        .circle(cutout_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00001490/gpt_generated.stl")