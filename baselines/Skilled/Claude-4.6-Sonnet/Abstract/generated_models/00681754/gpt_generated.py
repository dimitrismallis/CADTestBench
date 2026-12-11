
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0   # Length of the rectangle (X direction)
    rect_width  = 40.0   # Width of the rectangle (Y direction)
    rect_height = 20.0   # Height of the rectangular block

    # Cylinder diameter = 1/4th of the rectangle length
    cyl_diameter = rect_length / 4.0   # = 20.0 mm
    cyl_radius   = cyl_diameter / 2.0  # = 10.0 mm
    cyl_height   = 30.0                # Height of the cylinder on top

    # --- Step 1: Create the rectangular block ---
    # Draw a rectangle sketch on the XY plane and extrude it upward
    result = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)       # Rectangle centered at origin
        .extrude(rect_height)                # Extrude upward along +Z
    )

    # --- Step 2: Add a cylinder on top of the rectangular block ---
    # Select the top face of the block, create a workplane there,
    # draw a circle at the center, and extrude it upward
    result = (
        result
        .faces(">Z")                         # Select the top face (max Z)
        .workplane()                         # Create a workplane on that face
        .circle(cyl_radius)                  # Draw a circle at the center
        .extrude(cyl_height)                 # Extrude upward to form the cylinder
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681754/gpt_generated.stl")