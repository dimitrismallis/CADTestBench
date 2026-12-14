
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 100.0   # longer dimension of rectangle (along X)
    rect_width  = 90.0    # shorter dimension of rectangle (along Y)

    # Trapezium parameters
    # Base of trapezium ~ 2/3 of shorter side of rectangle (rect_width)
    trap_base   = (2.0 / 3.0) * rect_width   # ~60 mm
    # Angular sides ~ 1/10 of base length
    trap_side   = trap_base / 10.0            # ~6 mm
    # Base angle ~45 degrees
    trap_angle  = 45.0  # degrees
    # Top width from geometry: top = base - 2 * side * cos(45°)
    trap_top    = trap_base - 2.0 * trap_side * math.cos(math.radians(trap_angle))
    # Height of trapezium: side * sin(45°)
    trap_height = trap_side * math.sin(math.radians(trap_angle))

    # Extrusion thickness
    extrude_depth = 3.0  # small amount

    # --- Offset of trapezium center from rectangle edge center ---
    # "marginally to the right" means a small positive X offset
    trap_offset_x = 3.0  # mm to the right of center

    # --- Build the combined profile ---
    # Rectangle is centered at origin in XY plane.
    # Rectangle corners: X in [-rect_length/2, rect_length/2], Y in [-rect_width/2, rect_width/2]
    # The shorter edges are the ones parallel to Y axis (at X = ±rect_length/2).
    # We attach the trapezium to the RIGHT shorter edge (at X = +rect_length/2).
    # The trapezium extends outward in the +X direction.

    # Rectangle vertices (going counter-clockwise from bottom-right):
    rx = rect_length / 2.0
    ry = rect_width  / 2.0

    # Trapezium is attached to the right edge (x = rx).
    # Center of right edge is at (rx, 0).
    # Trapezium center is offset slightly to the right: center_x = rx, center_y = trap_offset_x
    # (offset in Y direction along the edge means "to the right" when looking at the right edge)
    cy = trap_offset_x  # center of trapezium base along Y

    # Trapezium base runs along x = rx, centered at y = cy
    # Base corners:
    tb_left  = (rx, cy - trap_base / 2.0)
    tb_right = (rx, cy + trap_base / 2.0)

    # Top corners (inset by side*cos(45°) on each side, height = side*sin(45°) outward in +X):
    inset = trap_side * math.cos(math.radians(trap_angle))
    tt_left  = (rx + trap_height, cy - trap_base / 2.0 + inset)
    tt_right = (rx + trap_height, cy + trap_base / 2.0 - inset)

    # Build the full outline as a closed wire using lineTo.
    # Start at bottom-left of rectangle, go clockwise:
    # Bottom-left -> Bottom-right -> (trapezium base bottom) -> trapezium top-right ->
    # trapezium top-left -> (trapezium base top) -> Top-right -> Top-left -> back to start

    # The right edge of the rectangle goes from (rx, -ry) to (rx, ry).
    # The trapezium base occupies from y = cy - trap_base/2 to y = cy + trap_base/2 on that edge.
    # We need to split the right edge around the trapezium attachment.

    # Check that trapezium base fits within the rectangle edge
    assert cy - trap_base / 2.0 >= -ry, "

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670960/gpt_generated.stl")