
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # U-shape overall footprint
    u_outer_w = 80.0   # X length
    u_outer_h = 60.0   # Y length
    wall = 12.0        # wall thickness of the U
    u_depth = 25.0     # extrusion height in Z

    # Square pads at bottom corners (slightly overlapping the U)
    sq_size = 18.0
    overlap = 3.0      # how much the square intrudes into the U footprint

    # --- Build U-shaped solid (rectangular U) ---
    # Construct U as outer rectangle minus inner rectangle that opens to the top:
    # Inner cut starts at the bottom and leaves the top bar removed (i.e., open at +Y).
    inner_w = u_outer_w - 2 * wall
    inner_h = u_outer_h - wall  # leaves bottom thickness = wall, open at top

    u_solid = (
        cq.Workplane("XY")
        .rect(u_outer_w, u_outer_h)
        .extrude(u_depth)
        .faces(">Z").workplane()
        .center(0, wall / 2)          # shift cut upward so bottom wall remains
        .rect(inner_w, inner_h)
        .cutBlind(-u_depth)
    )

    # --- Add two overlapping square extrusions at bottom-left and bottom-right corners ---
    # U outer bounds: x in [-u_outer_w/2, +u_outer_w/2], y in [-u_outer_h/2, +u_outer_h/2]
    # Place squares so they extend outward past the corners, but overlap inward by `overlap`.
    x_left_center  = -u_outer_w / 2 + (sq_size / 2 - overlap)
    x_right_center =  u_outer_w / 2 - (sq_size / 2 - overlap)
    y_bottom_center = -u_outer_h / 2 + (sq_size / 2 - overlap)

    squares = (
        cq.Workplane("XY")
        .pushPoints([
            (x_left_center, y_bottom_center),
            (x_right_center, y_bottom_center),
        ])
        .rect(sq_size, sq_size)
        .extrude(u_depth)
    )

    final_result = u_solid.union(squares)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00300037/gpt_generated.stl")