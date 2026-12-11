
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_width = 0.325804      # cylinder height (along Z)
    cyl_diameter = 0.651607   # cylinder diameter
    cyl_radius = cyl_diameter / 2.0

    block_width = 0.201998    # block dimension along cylinder axis (Y)
    block_height = 0.065161   # block height (Z)
    block_length = 0.839006   # block length (X, longer than cylinder diameter)

    # --- Build the cylinder (axis along Z) ---
    cylinder = cq.Workplane("XY").cylinder(cyl_width, cyl_radius)

    # The cylinder is centered at origin, so it spans Z from -cyl_width/2 to +cyl_width/2
    # The top of the cylinder is at Z = cyl_width / 2

    # --- Position the rectangular block ---
    # The block sits on top of the cylinder's curved surface, extruding outward from the top center.
    # It is centered in X (along the length), centered in Y (narrow width centered on cylinder axis),
    # and sits slightly raised relative to the top surface of the cylinder.

    # Top of cylinder at Z = cyl_width / 2
    cyl_top_z = cyl_width / 2.0

    # The block center in Z: place it so its bottom face aligns with the top of the cylinder
    # Block spans from cyl_top_z to cyl_top_z + block_height
    block_center_z = cyl_top_z + block_height / 2.0

    # Block is centered at X=0 (centered along its length)
    # Block is centered at Y=0 (centered along its width)
    block_center_x = 0.0
    block_center_y = 0.0

    # Create the rectangular block
    block = (
        cq.Workplane("XY")
        .box(block_length, block_width, block_height, centered=True)
        .translate((block_center_x, block_center_y, block_center_z))
    )

    # --- Combine cylinder and block ---
    final_result = cylinder.union(block)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00689273/gpt_generated.stl")