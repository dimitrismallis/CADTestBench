
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_diameter = 100.0   # Very large diameter
    cylinder_height   = 15.0    # Short height
    cutout_diameter   = 10.0    # Small circular cutout at center

    # Create the main short, wide cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_diameter / 2)
        # Select the top face and create a workplane for the cutout
        .faces(">Z")
        .workplane()
        # Cut a small circular hole through the center
        .hole(cutout_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009044/gpt_generated.stl")