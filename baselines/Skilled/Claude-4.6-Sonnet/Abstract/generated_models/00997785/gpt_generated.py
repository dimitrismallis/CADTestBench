
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    hex_diameter = 40.0      # Hexagon circumradius (vertex to center)
    hex_height   = 10.0      # Height of the hexagon extrusion
    sq_side      = 20.0      # Side length of the square
    sq_height    = 15.0      # Height of the square extrusion
    sq_rotation  = 22.5      # Rotation angle in degrees (not a multiple of 30°, so no edge is parallel to hex edges)

    # --- Step 1: Hexagon base ---
    # cq polygon uses the diameter of the circumscribed circle
    hex_part = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter)   # regular hexagon, flat-top by default
        .extrude(hex_height)
    )

    # --- Step 2: Square on top, rotated ---
    # Move to the top face of the hexagon, then draw and extrude the square
    square_part = (
        hex_part
        .faces(">Z")                # select the top face of the hexagon
        .workplane()                # new workplane on top face, centered
        .transformed(rotate=cq.Vector(0, 0, sq_rotation))  # rotate workplane by sq_rotation degrees around Z
        .rect(sq_side, sq_side)     # draw the square centered at origin
        .extrude(sq_height)         # extrude upward
    )

    final_result = square_part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997785/gpt_generated.stl")