
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_radius = 10.0      # Outer cylinder radius (mm)
    cylinder_height = 20.0   # Height of the cylinder (mm)
    hole_radius = 1.0        # Very small hole radius (mm)

    # --- Step 1: Draw the outer circle and extrude positively ---
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)          # Draw outer circle
        .extrude(cylinder_height)      # Positive extrusion to create the cylinder
    )

    # --- Step 2: Draw a very small circle on the top face and extrude negatively (cut) ---
    result = (
        result
        .faces(">Z")                   # Select the top face
        .workplane()                   # Set workplane on top face
        .circle(hole_radius)           # Draw a very small circle at center
        .cutThruAll()                  # Negative extrusion — cut hole through entire cylinder
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520776/gpt_generated.stl")