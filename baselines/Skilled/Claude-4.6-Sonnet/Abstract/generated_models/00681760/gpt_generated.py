
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width = 80.0      # larger dimension of rectangle (along X)
    rect_height = 40.0     # smaller dimension of rectangle (along Y)

    trap_short = rect_width   # shorter parallel side of trapezium (attaches to rectangle)
    trap_long = 120.0         # longer parallel side of trapezium
    trap_height = 50.0        # height of the trapezium (perpendicular distance between parallel sides)

    extrude_depth = 100.0     # extrusion depth (along Z)

    # --- Layout ---
    # Rectangle occupies Y from 0 to rect_height (i.e., -rect_height/2 to +rect_height/2 centered)
    # We'll build the profile in the XY plane, then extrude along Z.
    #
    # Rectangle corners (centered on X, starting at Y=0 going down):
    #   Bottom-left:  (-rect_width/2,  0)
    #   Bottom-right: ( rect_width/2,  0)
    #   Top-right:    ( rect_width/2,  rect_height)
    #   Top-left:     (-rect_width/2,  rect_height)
    #
    # The trapezium attaches its SHORT side to the bottom edge of the rectangle (Y=0).
    # The trapezium is "inverted" — short side at top (Y=0), long side below (Y = -trap_height).
    #
    # Trapezium corners (isosceles, centered on X):
    #   Top-left:     (-trap_short/2,  0)           <- shared with rectangle bottom-left
    #   Top-right:    ( trap_short/2,  0)           <- shared with rectangle bottom-right
    #   Bottom-right: ( trap_long/2,  -trap_height)
    #   Bottom-left:  (-trap_long/2,  -trap_height)

    half_rect  = rect_width  / 2.0
    half_short = trap_short  / 2.0
    half_long  = trap_long   / 2.0

    # Define all unique vertices of the combined profile (going counter-clockwise):
    # Start at bottom-left of trapezium, go CCW around the whole outline.
    pts = [
        (-half_long,  -trap_height),   # trapezium bottom-left
        ( half_long,  -trap_height),   # trapezium bottom-right
        ( half_short,  0.0),           # trapezium top-right / rectangle bottom-right
        ( half_rect,   rect_height),   # rectangle top-right
        (-half_rect,   rect_height),   # rectangle top-left
        (-half_short,  0.0),           # rectangle bottom-left / trapezium top-left
    ]

    # Build the closed 2D profile using the Fluent API
    wp = cq.Workplane("XY")

    # Move to the first point and draw lines through all vertices, then close
    wire = (
        wp
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(pts[5][0], pts[5][1])
        .close()
    )

    # Extrude the closed profile along Z
    final_result = wire.extrude(extrude_depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681760/gpt_generated.stl")