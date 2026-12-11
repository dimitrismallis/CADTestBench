
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_diameter = 1.5
    outer_radius = outer_diameter / 2  # 0.75 units

    height = 0.113636

    hole_diameter = 0.738636
    hole_radius = hole_diameter / 2  # 0.369318 units

    # Step 1: Create the base cylinder by drawing a circle and extruding it
    cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Step 2: Create a circular hole at the center through the entire height
    final_result = (
        cylinder
        .faces(">Z")
        .workplane()
        .circle(hole_radius)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670817/gpt_generated.stl")