
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    col_width = 0.416667      # width of each upright column
    horiz_thickness = 0.083333  # thickness of horizontal section
    extrude_height = 0.475    # extrusion height (depth into page)
    hole_diameter = 0.1375    # diameter of hole at center of horizontal surface

    # Overall table dimensions
    # The "U" shape (upside-down table viewed from front):
    # Two columns on left and right, connected by a horizontal bar at the top
    # When extruded, the horizontal bar is at the top (max Z)
    
    # Let's define the total width of the table
    # Total width = col_width + inner_gap + col_width
    # We'll set inner gap equal to col_width for a symmetric look
    inner_gap = col_width
    total_width = col_width + inner_gap + col_width  # = 3 * col_width
    
    # Total height of the U-shape profile
    col_height = col_width  # height of the columns (legs)
    total_profile_height = col_height + horiz_thickness  # columns + horizontal bar

    # Build the "U"-shaped profile as a closed wire
    # The U is oriented so the opening faces downward (-Y direction in the sketch)
    # Horizontal bar is at the top, two columns hang down
    #
    # Profile points (going clockwise from bottom-left of left column):
    # The sketch is in XY plane, extruded in Z
    #
    #  (0, col_height)-----(col_width, col_height)
    #       |                      |
    #  (0, 0)  (col_width,0)  (col_width+inner_gap, 0)  (total_width, 0)
    #                              |                           |
    #                    (col_width+inner_gap, col_height)  (total_width, col_height)
    #
    # Full U-shape outline (counterclockwise):
    # Bottom of left column -> up left column -> across top bar -> down right column -> bottom of right column
    # Then close across the bottom gap

    # Center the profile on origin
    x_offset = -total_width / 2.0
    y_offset = -total_profile_height / 2.0

    # Define U-shape vertices (profile in XY, will be extruded in Z)
    # Starting from bottom-left corner of left column, going counterclockwise
    pts = [
        (x_offset,                          y_offset),                          # 0: bottom-left of left col
        (x_offset + col_width,              y_offset),                          # 1: bottom-right of left col
        (x_offset + col_width,              y_offset + col_height),             # 2: top-right of left col (inner)
        (x_offset + col_width + inner_gap,  y_offset + col_height),             # 3: top-left of right col (inner)
        (x_offset + col_width + inner_gap,  y_offset),                          # 4: bottom-left of right col
        (x_offset + total_width,            y_offset),                          # 5: bottom-right of right col
        (x_offset + total_width,            y_offset + total_profile_height),   # 6: top-right corner
        (x_offset,                          y_offset + total_profile_height),   # 7: top-left corner
    ]

    # Build the U-shape using the fluent API
    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00996001/gpt_generated.stl")