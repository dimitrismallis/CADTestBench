
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cylinder_radius = 20.0
    cylinder_height = 30.0
    octagon_diameter = 25.0  # diameter of the circumscribed circle of the octagon

    # --- Step 1: Create the cylinder by sketching a circle and extruding ---
    cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # --- Step 2: Select the top face, create a workplane, sketch the octagon, and cut through ---
    final_result = (
        cylinder
        .faces(">Z")
        .workplane()
        .polygon(8, octagon_diameter)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997536/gpt_generated.stl")