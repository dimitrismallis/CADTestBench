
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.125       # X dimension
    width = 1.5          # Y dimension
    height = 0.039474    # Z dimension (thickness)

    hole_diameter = 0.059211
    hole_radius = hole_diameter / 2

    # Inset from edges
    inset_length = 0.108553   # inset from left edge (X direction)
    inset_width = 0.098684    # inset from top/bottom edges (Y direction)

    # --- Base rectangular plate ---
    # Box centered at origin by default
    base = cq.Workplane("XY").box(length, width, height)

    # --- Hole positions ---
    # Box is centered at origin:
    #   X ranges from -length/2 to +length/2
    #   Y ranges from -width/2  to +width/2
    #
    # "Left side" = minimum X side (negative X)
    # Holes are inset from the left edge by inset_length in X
    # and inset from top/bottom edges by inset_width in Y

    hole_x = -length / 2 + inset_length

    # Top hole: inset from top edge (+Y side)
    hole_y_top = width / 2 - inset_width

    # Bottom hole: inset from bottom edge (-Y side)
    hole_y_bottom = -(width / 2 - inset_width)

    # --- Add holes by cutting cylinders through the plate ---
    final_result = (
        base
        .faces(">Z")
        .workplane()
        .pushPoints([(hole_x, hole_y_top), (hole_x, hole_y_bottom)])
        .hole(hole_diameter)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670454/gpt_generated.stl")