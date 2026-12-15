
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    height = 1.5          # length of the cylinder (along horizontal axis)
    outer_diameter = 0.75
    inner_diameter = 0.3125
    outer_radius = outer_diameter / 2
    inner_radius = inner_diameter / 2

    # Create the hollow cylinder oriented horizontally (along X axis)
    # Use YZ plane so the cylinder extends along X axis
    outer_cylinder = (
        cq.Workplane("YZ")
        .circle(outer_radius)
        .extrude(height)
    )

    # Cut the inner hole through the cylinder
    hollow_cylinder = (
        outer_cylinder
        .faces(">X")
        .workplane()
        .circle(inner_radius)
        .cutThruAll()
    )

    return hollow_cylinder

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00004596/gpt_generated.stl")