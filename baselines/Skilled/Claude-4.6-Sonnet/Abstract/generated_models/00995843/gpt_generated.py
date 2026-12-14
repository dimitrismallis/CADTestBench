
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    large_radius = 20.0      # Radius of the large (base) cylinder
    large_height = 30.0      # Height of the large (base) cylinder

    small_radius = 10.0      # Half the radius of the large cylinder
    small_height = 15.0      # Smaller height for the top cylinder

    # Step 1: Create the large base cylinder
    # Draw a circle on the XY plane and extrude it upward
    result = (
        cq.Workplane("XY")
        .circle(large_radius)
        .extrude(large_height)
    )

    # Step 2: Select the top face of the large cylinder,
    # create a new workplane there, draw a smaller circle
    # centered at the same point, and extrude it upward
    result = (
        result
        .faces(">Z")          # Select the topmost face
        .workplane()          # Create a workplane on that face
        .circle(small_radius) # Draw the smaller circle (half the radius)
        .extrude(small_height) # Extrude upward by a smaller amount
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00995843/gpt_generated.stl")