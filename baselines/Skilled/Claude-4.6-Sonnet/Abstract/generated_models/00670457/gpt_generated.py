
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0   # long dimension of the rectangle
    rect_width  = 20.0   # short dimension of the rectangle (= trapezium base)
    
    trap_base   = rect_width   # base of trapezium (attached to rectangle)
    trap_top    = 10.0         # top (shorter parallel side) of trapezium
    trap_height = 30.0         # height of the trapezium
    
    extrude_depth = 10.0       # extrusion thickness

    # --- Build the combined 2D profile ---
    # Layout (in the XY plane):
    #
    #   Rectangle occupies x: [-rect_length/2, +rect_length/2], y: [-rect_width/2, +rect_width/2]
    #   We attach the trapezium to the +X short edge of the rectangle.
    #   The trapezium base runs along x = +rect_length/2,
    #   from y = -trap_base/2 to y = +trap_base/2.
    #   The trapezium apex (top) is centred at x = rect_length/2 + trap_height.
    #
    # Vertices (going counter-clockwise):
    #
    #  Rectangle corners:
    #   A = (-rect_length/2, -rect_width/2)
    #   B = (-rect_length/2, +rect_width/2)
    #   C = (+rect_length/2, +rect_width/2)   ← shared with trapezium base top
    #   D = (+rect_length/2, -rect_width/2)   ← shared with trapezium base bottom
    #
    #  Trapezium extra vertices (the two top corners):
    #   E = (rect_length/2 + trap_height, +trap_top/2)
    #   F = (rect_length/2 + trap_height, -trap_top/2)

    rl  = rect_length / 2
    rw  = rect_width  / 2
    tt  = trap_top    / 2
    th  = trap_height

    # Define all vertices of the combined outline
    A = (-rl,      -rw)
    B = (-rl,      +rw)
    C = (+rl,      +rw)
    E = (+rl + th, +tt)
    F = (+rl + th, -tt)
    D = (+rl,      -rw)

    # Build the closed wire by drawing line segments through all vertices
    result = (
        cq.Workplane("XY")
        .moveTo(*A)
        .lineTo(*B)
        .lineTo(*C)
        .lineTo(*E)
        .lineTo(*F)
        .lineTo(*D)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670457/gpt_generated.stl")