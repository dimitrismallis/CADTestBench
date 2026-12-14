
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # U-shape overall footprint
    u_outer_w = 80.0
    u_outer_h = 60.0
    wall = 10.0          # thickness of the U walls
    depth = 25.0         # extrusion height along +Z

    # Corner squares
    sq_size = 18.0
    overlap = 3.0        # how much each square overlaps into the U footprint

    # --- Build U-shaped solid (rectangular U) ---
    # Create an outer rectangle and subtract an inner rectangle that is open at the top,
    # leaving a U shape (bottom bar + two side legs).
    u_profile = (
        cq.Workplane("XY")
        .rect(u_outer_w, u_outer_h)
        .rect(u_outer_w - 2 * wall, u_outer_h - wall)  # inner cutout (open at top)
    )

    u_solid = u_profile.extrude(depth)

    # --- Add two overlapping corner squares at bottom-left and bottom-right ---
    # Coordinate system: U is centered at origin.
    # Bottom edge is at y = -u_outer_h/2, left edge at x = -u_outer_w/2, right edge at x = +u_outer_w/2.
    # Place squares so they sit outside the bottom corners but overlap inward by `overlap`.
    left_sq_center = (
        -u_outer_w / 2 + sq_size / 2 - overlap,
        -u_outer_h / 2 + sq_size / 2 - overlap
    )
    right_sq_center = (
        +u_outer_w / 2 - sq_size / 2 + overlap,
        -u_outer_h / 2 + sq_size / 2 - overlap
    )

    squares = (
        cq.Workplane("XY")
        .center(left_sq_center[0], left_sq_center[1])
        .rect(sq_size, sq_size)
        .center(right_sq_center[0] - left_sq_center[0], right_sq_center[1] - left_sq_center[1])
        .rect(sq_size, sq_size)
        .extrude(depth)
    )

    final_result = u_solid.union(squares)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00300037/gpt_generated.stl")