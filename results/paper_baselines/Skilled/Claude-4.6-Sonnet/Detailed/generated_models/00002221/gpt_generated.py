
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.0625   # short dimension
    width  = 0.75     # long dimension
    height = 0.0034   # thickness

    # --- Rectangle 1: lies flat on the XY plane (the "floor") ---
    # Oriented so its long axis runs along Y, short axis along X
    # Centered at origin → spans X: [-length/2, +length/2], Y: [-width/2, +width/2], Z: [0, height]
    floor_rect = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))
    )

    # --- Rectangle 2: stands vertically (the "wall") ---
    # It shares the edge at X = +length/2 of the floor rectangle.
    # The wall rises from Z=0 upward, with its thickness extending in the +X direction.
    # Its long axis also runs along Y (width = 0.75), short axis along Z (length = 0.0625),
    # and its thickness (height = 0.0034) extends in the +X direction.
    #
    # We build it on the YZ plane, extruding in the +X direction.
    # Position it so its inner face (at X = length/2) aligns with the outer edge of the floor.
    wall_rect = (
        cq.Workplane("YZ")
        .box(width, length, height, centered=(True, True, False))
        # After box: spans Y: [-width/2, +width/2], Z: [-length/2, +length/2], X: [0, height]
        # Translate so the wall starts at X = length/2 (outer edge of floor)
        .translate((length / 2, 0, 0))
        # Rotate 90° around Y so the wall stands vertically:
        # The box currently has its "height" (thickness) along X and its short side along Z.
        # We want the short side (length=0.0625) to go along Z (vertical) and
        # thickness (height=0.0034) along X.
    )

    # Let's rebuild the wall more explicitly for clarity:
    # Wall: long axis = Y (width=0.75), vertical axis = Z (length=0.0625), thickness = X (height=0.0034)
    # Inner face at X = length/2, outer face at X = length/2 + height
    # Bottom of wall at Z = 0, top at Z = length (= 0.0625)
    wall_rect = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(length / 2 + height / 2, 0, length / 2))
        .box(height, width, length, centered=(True, True, True))
    )

    # Combine both rectangles into one compound
    final_result = floor_rect.union(wall_rect)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00002221/gpt_generated.stl")