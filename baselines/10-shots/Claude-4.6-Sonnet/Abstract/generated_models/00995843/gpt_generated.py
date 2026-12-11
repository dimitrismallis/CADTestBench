
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    large_radius = 20      # mm - radius of the base cylinder
    large_height = 30      # mm - height of the base cylinder
    small_radius = 10      # mm - half the radius of the large cylinder
    small_height = 15      # mm - smaller extrusion height for the top cylinder

    # Create the base (larger) cylinder
    base_cylinder = (
        cq.Workplane("XY")
        .circle(large_radius)
        .extrude(large_height)
    )

    # Create the smaller cylinder on top of the larger one
    # Move the workplane to the top face of the base cylinder
    tiered_object = (
        base_cylinder
        .faces(">Z")          # Select the top face
        .workplane()           # Set workplane on top face
        .circle(small_radius)  # Draw smaller circle (half the radius)
        .extrude(small_height) # Extrude upward by a smaller amount
    )

    return tiered_object

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00995843/gpt_generated.stl")