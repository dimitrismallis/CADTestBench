
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 0.18
    inner_radius = 0.165  # marginally smaller radius for the cut
    sector_angle = 30     # degrees for the minor sector

    # Rectangle path dimensions
    rect_width = 0.0075
    rect_height = 0.750037
    rect_center_x = -0.00375
    rect_center_y = 0.0

    # --- Step 1: Create the sweep path from a rectangle on XY plane ---
    # The path is a rectangle centered at (rect_center_x, rect_center_y)
    path = (
        cq.Workplane("XY")
        .center(rect_center_x, rect_center_y)
        .rect(rect_width, rect_height)
    )

    # --- Step 2: Create the outer sector profile on XZ plane ---
    # Minor sector: a pie-slice shape
    # We'll build it as a closed wire: origin -> arc -> back to origin
    half_angle = math.radians(sector_angle / 2)

    # Points for the sector on XZ plane (X and Z coordinates)
    # Start point on the arc
    x_start = outer_radius * math.cos(-half_angle)
    z_start = outer_radius * math.sin(-half_angle)
    # End point on the arc
    x_end = outer_radius * math.cos(half_angle)
    z_end = outer_radius * math.sin(half_angle)
    # Mid point on the arc (at angle 0)
    x_mid = outer_radius
    z_mid = 0.0

    # Build the outer sector profile on XZ plane
    outer_profile = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(x_start, z_start)
        .threePointArc((x_mid, z_mid), (x_end, z_end))
        .close()
    )

    # --- Step 3: Sweep the outer profile along the rectangular path ---
    # We need to sweep the sector profile along the rectangular path
    # Get the path wire
    path_wire = path.wire()

    outer_solid = outer_profile.sweep(path_wire, makeSolid=True, isFrenet=False)

    # --- Step 4: Create the inner sector profile for cutting ---
    x_start_i = inner_radius * math.cos(-half_angle)
    z_start_i = inner_radius * math.sin(-half_angle)
    x_end_i = inner_radius * math.cos(half_angle)
    z_end_i = inner_radius * math.sin(half_angle)
    x_mid_i = inner_radius
    z_mid_i = 0.0

    inner_profile = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(x_start_i, z_start_i)
        .threePointArc((x_mid_i, z_mid_i), (x_end_i, z_end_i))
        .close()
    )

    # --- Step 5: Sweep the inner profile and subtract ---
    inner_solid = inner_profile.sweep(path_wire, makeSolid=True, isFrenet=False)

    # Boolean cut: subtract inner from outer
    result = outer_solid.cut(inner_solid)

    # --- Step 6: Translate and rotate ---
    # Translate to (0.180047, -0.375015, 0)
    result = result.translate((0.180047, -0.375015, 0))

    # Rotate 180 degrees around Z-axis
    result = result.rotate((0, 0, 0), (0, 0, 1), 180)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00684841/gpt_generated.stl")