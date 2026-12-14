
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # U-shape outer dimensions
    outer_width  = 60.0
    outer_height = 80.0   # total height of the U in Y direction
    wall_thick   = 12.0   # thickness of the U walls (left, right, bottom)
    extrude_h    = 20.0   # extrusion height along Z

    # Square peg dimensions
    sq_size      = 18.0   # side length of each square
    overlap      = 4.0    # how much each square overlaps into the U corner

    # --- U-shaped profile (drawn on XY plane) ---
    # The U is open at the top (+Y direction).
    # Outer rectangle: width=outer_width, height=outer_height, centered at origin.
    # Inner cutout: removes the top-center portion, leaving left wall, right wall, bottom wall.

    # Outer boundary corners (centered at origin):
    #   bottom-left  (-outer_width/2, -outer_height/2)
    #   bottom-right ( outer_width/2, -outer_height/2)
    #   top-right    ( outer_width/2,  outer_height/2)
    #   top-left     (-outer_width/2,  outer_height/2)

    # Inner cutout (the open mouth of the U):
    #   bottom-left  (-outer_width/2 + wall_thick, -outer_height/2 + wall_thick)
    #   bottom-right ( outer_width/2 - wall_thick, -outer_height/2 + wall_thick)
    #   top-right    ( outer_width/2 - wall_thick,  outer_height/2)   ← open at top
    #   top-left     (-outer_width/2 + wall_thick,  outer_height/2)   ← open at top

    ox = outer_width  / 2.0
    oy = outer_height / 2.0
    ix = ox - wall_thick
    iy = -oy + wall_thick   # inner bottom Y

    # Build the U profile as a closed wire using lineTo
    u_profile = (
        cq.Workplane("XY")
        .moveTo(-ox, -oy)
        .lineTo( ox, -oy)
        .lineTo( ox,  oy)
        .lineTo( ix,  oy)
        .lineTo( ix,  iy)
        .lineTo(-ix,  iy)
        .lineTo(-ix,  oy)
        .lineTo(-ox,  oy)
        .close()
        .extrude(extrude_h)
    )

    # --- Square at bottom-left corner ---
    # The U's bottom-left outer corner is at (-ox, -oy).
    # We want the square to overlap by `overlap` into the U wall.
    # Place the square so its top-right corner is at (-ox + overlap, -oy + overlap),
    # meaning the square extends from (-ox - sq_size + overlap) to (-ox + overlap) in X
    # and from (-oy - sq_size + overlap) to (-oy + overlap) in Y.

    sq_left_cx = -ox - sq_size/2.0 + overlap   # center X of left square
    sq_left_cy = -oy - sq_size/2.0 + overlap   # center Y of left square

    left_square = (
        cq.Workplane("XY")
        .center(sq_left_cx, sq_left_cy)
        .rect(sq_size, sq_size)
        .extrude(extrude_h)
    )

    # --- Square at bottom-right corner ---
    # Mirror of the left square about the Y-axis.
    sq_right_cx =  ox + sq_size/2.0 - overlap
    sq_right_cy = -oy - sq_size/2.0 + overlap

    right_square = (
        cq.Workplane

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00300037/gpt_generated.stl")