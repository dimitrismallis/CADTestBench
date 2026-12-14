
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Workbench dimensions
    bench_length = 120   # X direction
    bench_width  = 40    # Y direction (length ≈ 3× width)
    bench_depth  = 40    # Z direction (depth = width)
    wall_thick   = 4     # thickness of hollow top

    # Leg dimensions
    leg_width    = 8     # X direction (leg width)
    leg_thick    = 8     # Y direction (leg thickness, same as width)
    leg_height   = 60    # Z direction (≈ 3× leg_width)

    # Rod dimensions
    rod_radius   = 3.5   # marginally less than leg_width/2 = 4

    # ── Top surface (hollow box) ──────────────────────────────────────────────
    # Outer shell
    top_outer = (
        cq.Workplane("XY")
        .box(bench_length, bench_width, bench_depth, centered=True)
    )
    # Inner cavity (open at bottom)
    top_inner = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, 0, wall_thick / 2))
        .box(
            bench_length - 2 * wall_thick,
            bench_width  - 2 * wall_thick,
            bench_depth  - wall_thick,
            centered=True
        )
    )
    top = top_outer.cut(top_inner)

    # The top box is centred at Z=0, so its bottom face is at Z = -bench_depth/2
    top_bottom_z = -bench_depth / 2

    # ── Legs ─────────────────────────────────────────────────────────────────
    # Legs hang downward from the bottom of the top surface.
    # Each leg is centred in Y (perpendicular to the bench length).
    # Left leg centred at X = -(bench_length/2 - leg_width/2 - wall_thick)
    # Right leg centred at X = +(bench_length/2 - leg_width/2 - wall_thick)

    leg_x_offset = bench_length / 2 - leg_width / 2 - wall_thick
    # Leg centre in Z: top of leg at top_bottom_z, bottom at top_bottom_z - leg_height
    leg_z_centre = top_bottom_z - leg_height / 2

    left_leg = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(-leg_x_offset, 0, leg_z_centre))
        .box(leg_width, leg_thick, leg_height, centered=True)
    )

    right_leg = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(leg_x_offset, 0, leg_z_centre))
        .box(leg_width, leg_thick, leg_height, centered=True)
    )

    # ── Connecting rod ────────────────────────────────────────────────────────
    # Horizontal cylinder along X axis connecting the inner faces of the legs,
    # positioned near the bottom of the legs.
    rod_z = top_bottom_z - leg_height + rod_radius + 2   # near the bottom
    rod_length = 2 * leg_x_offset - leg_width            # gap between inner faces

    rod = (
        cq.Workplane("XZ")
        .transformed(offset=cq.Vector(0, rod_z, 0))   # XZ plane: X stays X, Y→Z
        .circle(rod_radius)
        .extrude(rod_length, both=True)
    )

    # ── Assemble ──────────────────────────────────────────────────────────────
    result = top.union(left_leg).union(right_leg).union(rod)
    return result

final_

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00851553/gpt_generated.stl")