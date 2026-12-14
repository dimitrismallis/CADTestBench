
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    outer_radius = 20.0      # Outer cylinder radius in mm
    cylinder_height = 50.0   # Cylinder height in mm
    hole_radius = 1.0        # Very small hole radius in mm

    # Step 1: Create the outer cylinder by drawing the outer circle and extruding positively
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)          # Draw outer circle
        .extrude(cylinder_height)      # Positive extrusion upward
    )

    # Step 2: Draw a very small circle on the top face and negatively extrude (cut through)
    result = (
        result
        .faces(">Z").workplane()       # Select top face and set workplane
        .circle(hole_radius)           # Draw very small circle at center
        .cutThruAll()                  # Negative extrusion — cut hole through entire cylinder
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520776/gpt_generated.stl")