
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    u_length = 0.75
    u_width = 0.199115
    u_height = 0.165929

    sq_w = 0.126106   # square width (along X)
    sq_h = 0.225664   # square height (along Y)

    # Wall thickness of the U-shape
    # The U is open at the top (in Y direction), so we need a wall thickness
    # We'll define the U as: two vertical arms + a bottom bar
    # Let's use a wall thickness equal to u_width (the U width parameter)
    wall_t = u_width  # thickness of U arms and base

    # U-shape dimensions:
    # Overall bounding box: u_length (X) x some_depth (Y)
    # The U opens upward (+Y direction)
    # Bottom bar: full width (u_length) x wall_t (Y)
    # Left arm:  wall_t (X) x total_depth (Y)
    # Right arm: wall_t (X) x total_depth (Y)
    # We'll set total depth so the inner opening is meaningful
    # Let total_depth = u_length * 0.5 (arbitrary, making a reasonable U)
    total_depth = u_length * 0.5  # depth of U in Y direction

    # --- Build U-shaped profile using Sketch API ---
    # U opens in +Y direction
    # Outer rectangle: (0,0) to (u_length, total_depth)
    # Inner cutout:    (wall_t, wall_t) to (u_length - wall_t, total_depth)
    # i.e., remove the inner top portion leaving two arms and a base

    # Draw U as a closed wire:
    # Start at bottom-left corner (0, 0), go clockwise:
    # (0,0) -> (u_length, 0) -> (u_length, total_depth) ->
    # (u_length - wall_t, total_depth) -> (u_length - wall_t, wall_t) ->
    # (wall_t, wall_t) -> (wall_t, total_depth) ->
    # (0, total_depth) -> (0, 0)

    u_shape = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(u_length, 0)
        .lineTo(u_length, total_depth)
        .lineTo(u_length - wall_t, total_depth)
        .lineTo(u_length - wall_t, wall_t)
        .lineTo(wall_t, wall_t)
        .lineTo(wall_t, total_depth)
        .lineTo(0, total_depth)
        .close()
        .extrude(u_height)
    )

    # --- Square pads at bottom-left and bottom-right corners ---
    # Bottom-left corner of U is at (0, 0)
    # Square slightly overlaps: center it so it overlaps the corner
    # Square dimensions: sq_w (X) x sq_h (Y)
    # "slightly overlaps" means the square extends inward into the U arm

    # Left square: positioned so its right edge overlaps into the left arm
    # Place it centered at x = -sq_w/2 + wall_t*0.5, y = sq_h/2 - small_overlap
    # Simpler: left square bottom-left at (-sq_w * 0.3, -sq_h * 0.3)
    overlap = 0.02  # overlap amount

    # Left square: bottom-left corner at (-sq_w + overlap, -sq_h + overlap)
    # so it overlaps the U's bottom-left corner
    left_sq_x = -sq_w + overlap   # left edge of square
    left_sq_y = -sq_h + overlap   # bottom edge of square
    # Center of left square:
    left_cx = left_sq_x + sq_w / 2

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00300037/gpt_generated.stl")