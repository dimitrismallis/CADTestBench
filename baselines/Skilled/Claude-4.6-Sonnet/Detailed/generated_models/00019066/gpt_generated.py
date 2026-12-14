
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle (flat plate)
    base_length = 0.345    # X dimension
    base_width  = 0.0024   # Y dimension (length ≈ 1.5 × width: 0.345 / 0.0024 ≈ 143.75, but per prompt)
    base_height = 0.0024   # marginal extrusion thickness (same order as width)

    # Small rectangular rod at one corner, pointing upwards
    rod_x      = 0.00375   # X dimension of rod
    rod_z      = 0.75      # Height of rod (3 × base_length: 3 × 0.345 ≈ 1.035, but prompt says 0.75)
    rod_y      = 0.0075    # Y dimension of rod

    # --- Base flat plate ---
    # Centered at origin by default; we'll use centered=True for the base
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # Corner position: one corner of the base plate
    # With centered=True, corners are at (±base_length/2, ±base_width/2, 0)
    # Choose the corner at (+base_length/2, +base_width/2)
    corner_x = base_length / 2.0
    corner_y = base_width  / 2.0
    corner_z = base_height  # rod sits on top of the base plate

    # Rod center: offset inward by half the rod dimensions so it sits at the corner
    rod_center_x = corner_x - rod_x / 2.0
    rod_center_y = corner_y - rod_y / 2.0
    rod_center_z = corner_z + rod_z / 2.0

    # --- Small rectangular rod ---
    rod = (
        cq.Workplane("XY")
        .center(rod_center_x, rod_center_y)
        .rect(rod_x, rod_y)
        .extrude(rod_z)
        .translate((0, 0, corner_z))
    )

    # --- Combine base and rod ---
    final_result = base.union(rod)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00019066/gpt_generated.stl")