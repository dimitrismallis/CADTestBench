
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0   # longer side of rectangle
    rect_width  = 40.0   # shorter side (approx half of longer)

    # Right trapezoid dimensions:
    # - longer base connects to one end of the rectangle
    # - shorter base creates the "tier" step
    trap_long_base  = rect_width   # matches the rectangle's short side (40)
    trap_short_base = rect_width / 2.0  # 20 — upper tier
    trap_height     = rect_length / 2.0 # 40 — depth of the trapezoid section

    extrude_depth = 20.0  # height of the extruded solid

    # --- Build the combined 2D profile ---
    # Layout in the XY plane:
    #
    #   Rectangle occupies X: [0, rect_length], Y: [0, rect_width]
    #   Trapezoid is attached at X = rect_length, spanning Y: [0, rect_width]
    #   The right trapezoid has:
    #     - long base  at X = rect_length,  Y: [0, trap_long_base]   (= [0, 40])
    #     - short base at X = rect_length + trap_height, Y: [0, trap_short_base] (= [0, 20])
    #     - right angle at (rect_length, 0) and (rect_length + trap_height, 0)
    #
    # Vertices (counter-clockwise):
    #   P0 = (0,               0)
    #   P1 = (rect_length,     0)
    #   P2 = (rect_length + trap_height, 0)
    #   P3 = (rect_length + trap_height, trap_short_base)
    #   P4 = (rect_length,     trap_long_base)   = (rect_length, rect_width)
    #   P5 = (0,               rect_width)

    p0 = (0,                          0)
    p1 = (rect_length,                0)
    p2 = (rect_length + trap_height,  0)
    p3 = (rect_length + trap_height,  trap_short_base)
    p4 = (rect_length,                trap_long_base)
    p5 = (0,                          rect_width)

    # Draw the closed wire using the Fluent API
    profile = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .lineTo(*p4)
        .lineTo(*p5)
        .close()
    )

    # Extrude the combined profile upward in Z
    result = profile.extrude(extrude_depth)

    # Center the result at the world origin for nicer viewing
    bb = result.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    result = result.translate((-cx, -cy, -cz))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00675498/gpt_generated.stl")