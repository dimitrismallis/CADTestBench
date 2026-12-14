
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters for the first trapezoid ---
    # Right trapezoid: bottom base, top base, height, extrusion depth
    b1_bottom = 40.0   # bottom base length
    b1_top    = 25.0   # top base length
    b1_height = 20.0   # height of trapezoid profile
    b1_depth  = 30.0   # extrusion depth

    # --- Parameters for the second trapezoid (slightly larger, much less extruded) ---
    b2_bottom = 46.0   # slightly larger bottom base
    b2_top    = 30.0   # slightly larger top base
    b2_height = 23.0   # slightly larger height
    b2_depth  =  6.0   # substantially less extruded

    # --- Build the first right trapezoid ---
    # A right trapezoid has one vertical (90°) leg and one slanted leg.
    # Vertices (in 2D, on XY plane):
    #   (0, 0)           -> bottom-left (right angle corner)
    #   (b1_bottom, 0)   -> bottom-right
    #   (0, b1_height)   -> top-left (the vertical leg gives the right angle here)
    #   (b1_top, b1_height) -> top-right (slanted side connects bottom-right to top-right... wait)
    # Actually for a right trapezoid:
    #   bottom-left (0,0), bottom-right (b1_bottom, 0),
    #   top-left (0, b1_height), top-right (b1_top, b1_height)
    # The left leg is vertical (right angle at bottom-left and top-left).

    trap1 = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(b1_bottom, 0)
        .lineTo(b1_top, b1_height)
        .lineTo(0, b1_height)
        .close()
        .extrude(b1_depth)
    )

    # --- Build the second right trapezoid ---
    # Same orientation (right trapezoid, vertical left leg).
    # We want to attach it to one side of the first shape.
    # We'll attach it to the front face (the face at Z=0, i.e. the -Z face of trap1).
    # The second trapezoid will be extruded in the -Z direction from Z=0.
    #
    # To align it nicely, we center it relative to the first trapezoid's profile.
    # The first profile spans x: [0, b1_bottom], y: [0, b1_height].
    # The second profile spans x: [0, b2_bottom], y: [0, b2_height].
    # We'll offset the second trapezoid so it's centered on the first face.

    x_offset = (b1_bottom - b2_bottom) / 2.0
    y_offset = (b1_height - b2_height) / 2.0

    trap2 = (
        cq.Workplane("XY")
        .moveTo(x_offset, y_offset)
        .lineTo(x_offset + b2_bottom, y_offset)
        .lineTo(x_offset + b2_top,    y_offset + b2_height)
        .lineTo(x_offset,              y_offset + b2_height)
        .close()
        .extrude(-b2_depth)   # extrude in -Z direction to attach to front face
    )

    # --- Combine both shapes ---
    final_result = trap1.union(trap2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00523882/gpt_generated.stl")