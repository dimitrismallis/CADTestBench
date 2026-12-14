
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_width = 60    # larger side of rectangle (X direction)
    rect_height = 30   # smaller side of rectangle (Y direction)
    
    # Trapezium dimensions
    # The shorter parallel edge of the trapezium attaches to the larger edge of the rectangle
    trap_short = rect_width   # shorter parallel side = larger side of rectangle (60mm)
    trap_long = 100           # longer parallel side
    trap_height = 40          # height of the trapezium (Y direction)
    
    # Extrusion depth
    extrude_depth = 80
    
    # We'll build the combined profile in the XY plane, then extrude in Z.
    # 
    # Layout (in XY plane):
    # Rectangle occupies Y from 0 to rect_height, X from -rect_width/2 to +rect_width/2
    # Trapezium sits above the rectangle (Y from rect_height to rect_height + trap_height)
    # The short side of the trapezium (length = rect_width) connects to the top of the rectangle
    # The long side of the trapezium (length = trap_long) is at the top
    #
    # This creates an inverted trapezoid on top of a rectangle when viewed from the side.
    
    # Vertices of the combined shape (going around):
    # Rectangle bottom-left, bottom-right, then trapezium going up
    
    half_rect = rect_width / 2
    half_short = trap_short / 2   # = half_rect
    half_long = trap_long / 2
    
    y0 = 0                          # bottom of rectangle
    y1 = rect_height                # top of rectangle / bottom of trapezium (short side)
    y2 = rect_height + trap_height  # top of trapezium (long side)
    
    # Combined polygon vertices (counter-clockwise):
    # Start at bottom-left of rectangle
    points = [
        (-half_rect, y0),   # bottom-left of rectangle
        ( half_rect, y0),   # bottom-right of rectangle
        ( half_rect, y1),   # top-right of rectangle = right end of trapezium short side
        ( half_long, y2),   # top-right of trapezium (long side)
        (-half_long, y2),   # top-left of trapezium (long side)
        (-half_rect, y1),   # left end of trapezium short side = top-left of rectangle
    ]
    
    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(extrude_depth)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681760/gpt_generated.stl")