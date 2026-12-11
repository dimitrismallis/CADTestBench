
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    diameter = 1.5
    radius = diameter / 2.0
    height = 0.440903  # along the cylinder axis

    # Create the cylinder with its axis along +X by sketching on the YZ plane
    final_result = (
        cq.Workplane("YZ")
        .circle(radius)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670106/gpt_generated.stl")