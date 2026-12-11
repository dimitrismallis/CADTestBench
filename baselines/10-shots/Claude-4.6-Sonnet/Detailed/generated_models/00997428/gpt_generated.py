
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer cylinder
    outer_radius = 0.503822 / 2
    outer_height = 0.75

    outer_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(outer_height)
    )

    # Inner hollow - negatively extruded downward from the top
    inner_radius = 0.426316 / 2
    hollow_depth = 0.710526

    # Start from the top face and extrude downward (cut)
    bucket = (
        outer_cylinder
        .faces(">Z").workplane()
        .circle(inner_radius)
        .cutBlind(hollow_depth)
    )

    # Horizontal rod (handle pin) passing through both sides of the cylinder
    # Rod diameter: 0.05921, length: 0.631579
    rod_radius = 0.05921 / 2
    rod_length = 0.631579

    # Position: towards the top with a margin of 0.049342 from the top edge
    rod_z = outer_height - 0.049342

    # The rod runs along the X axis, centered at the cylinder axis
    # Create rod in XZ plane (horizontal rod along X direction)
    rod = (
        cq.Workplane("YZ")
        .workplane(offset=-rod_length / 2)
        .circle(rod_radius)
        .extrude(rod_length)
    )

    # Translate rod to the correct Z position
    rod = rod.translate((0, 0, rod_z))

    # Union the rod with the bucket
    result = bucket.union(rod)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997428/gpt_generated.stl")