
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    cyl_diameter = 0.651607
    cyl_radius = cyl_diameter / 2
    cyl_width = 0.325804  # height/length of cylinder along its axis

    # Rectangular block dimensions
    block_width = 0.201998   # narrow dimension (along cylinder axis)
    block_height = 0.065161  # short vertical dimension
    block_length = 0.839006  # longer than cylinder diameter

    # Create the main cylinder lying on its side (axis along X)
    # Cylinder axis along Z by default, so we'll orient it along X
    cylinder = (
        cq.Workplane("YZ")
        .circle(cyl_radius)
        .extrude(cyl_width)
    )
    # This creates cylinder with axis along X, from x=0 to x=cyl_width
    # Center it at x = cyl_width/2
    # Actually, extrude goes in +X direction from YZ plane at x=0
    # Let's center the cylinder at origin
    cylinder = (
        cq.Workplane("YZ")
        .circle(cyl_radius)
        .extrude(cyl_width)
        .translate((-cyl_width/2, 0, 0))
    )

    # The rectangular block sits on top of the cylinder (at +Z = cyl_radius)
    # It's centered on the cylinder, slightly raised
    # Block dimensions: length along Y (0.839006), width along X (0.201998), height along Z (0.065161)
    
    # Position: centered in X and Y, bottom of block at top of cylinder (z = cyl_radius)
    block = (
        cq.Workplane("XY")
        .box(block_width, block_length, block_height, centered=True)
        .translate((0, 0, cyl_radius + block_height / 2))
    )

    result = cylinder.union(block)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00689273/gpt_generated.stl")