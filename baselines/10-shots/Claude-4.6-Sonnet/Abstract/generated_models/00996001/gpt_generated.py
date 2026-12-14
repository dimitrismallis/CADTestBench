
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    table_width = 60      # total width of the table
    table_depth = 40      # depth (extrusion length)
    
    col_width = 20        # width of each upright column (leg)
    horiz_thickness = 10  # thickness of the horizontal section (tabletop, now on bottom when inverted)
    col_height = 30       # height of the columns (legs going upward)
    
    # The horizontal section width is half the column width per the prompt:
    # "upright columns have twice the width of the horizontal section"
    # So horizontal section thickness = col_width / 2 = 10 (already set above)
    
    # Total height = col_height + horiz_thickness
    total_height = col_height + horiz_thickness
    
    # Build the U-shaped profile in the XZ plane (X = width, Z = height)
    # The U-shape (upside-down U = inverted table shape):
    # - Two columns on the left and right
    # - Horizontal bar connecting them at the top (which is the tabletop, inverted)
    # 
    # Profile points (closed polygon) for the U-shape:
    # Starting from bottom-left, going clockwise:
    #
    #   +-----------+
    #   |           |   <- horizontal section (thickness = horiz_thickness)
    #   +--+     +--+
    #      |     |      <- gap between columns
    #      |     |      <- columns (height = col_height)
    #      +     +
    #
    # Coordinates (origin at bottom-center):
    half_w = table_width / 2.0
    
    # U-shape points (the opening faces downward, like an upside-down table)
    # Bottom of columns at Z=0, top of horizontal section at Z=total_height
    pts = [
        (-half_w, 0),                              # bottom-left outer
        (-half_w, total_height),                   # top-left outer
        ( half_w, total_height),                   # top-right outer
        ( half_w, 0),                              # bottom-right outer
        ( half_w - col_width, 0),                  # bottom-right inner (start of gap)
        ( half_w - col_width, col_height),         # top-right inner column
        (-(half_w - col_width), col_height),       # top-left inner column
        (-(half_w - col_width), 0),                # bottom-left inner (end of gap)
    ]
    
    # Create the U-shaped profile and extrude along Y axis
    result = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(table_depth)
    )
    
    # The horizontal surface (tabletop) is at Z = total_height (top face)
    # Create a small circular hole at the center of the horizontal surface
    hole_diameter = 8  # mm
    
    result = (
        result
        .faces(">Z")          # select the top face (horizontal surface)
        .workplane()
        .hole(hole_diameter)  # drill through-hole at center
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00996001/gpt_generated.stl")