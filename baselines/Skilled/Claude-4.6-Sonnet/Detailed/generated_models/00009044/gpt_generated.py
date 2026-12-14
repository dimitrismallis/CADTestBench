
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_height = 0.375
    cylinder_diameter = 1.5
    cylinder_radius = cylinder_diameter / 2

    cutout_diameter = 0.237219
    cutout_radius = cutout_diameter / 2

    # Create the main cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_radius)
    )

    # Add a circular cutout at the center (through the full height)
    result = (
        result
        .faces(">Z")
        .workplane()
        .circle(cutout_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009044/gpt_generated.stl")