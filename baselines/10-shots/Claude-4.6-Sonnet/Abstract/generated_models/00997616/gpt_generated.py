
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    rect_width = 80   # longer edge (horizontal)
    rect_height = 50  # shorter edge (vertical)
    
    # Triangle on top: isosceles triangle with base = rect_width
    tri_height = 30   # height of the triangle above the rectangle
    
    # Corner cutout size (small right-triangle cutouts at bottom corners)
    cutout = 10  # leg length of the corner cutout triangles
    
    # Extrusion thickness
    thickness = 5
    
    # Define the pentagon-like shape as a closed polygon using vertices
    # Starting from bottom-left, going clockwise:
    # Bottom edge goes from left to right, with corner cutouts
    # The cutouts remove small triangles from bottom-left and bottom-right corners
    
    # Bottom-left corner cutout: instead of a sharp corner at (-w/2, -h/2),
    # we cut a small triangle by going: start at (-w/2 + cutout, -h/2),
    # then up-left to (-w/2, -h/2 + cutout)
    
    # Bottom-right corner cutout: instead of sharp corner at (w/2, -h/2),
    # we go from (w/2, -h/2 + cutout) then down-left to (w/2 - cutout, -h/2)
    
    w = rect_width / 2
    h = rect_height / 2
    
    # Vertices (counter-clockwise from bottom-left cutout start):
    pts = [
        (-w + cutout, -h),          # bottom-left cutout start
        (w - cutout,  -h),          # bottom-right cutout start
        (w,           -h + cutout), # bottom-right cutout end (up the right side)
        (w,            h),          # top-right corner of rectangle
        (0,            h + tri_height),  # apex of triangle
        (-w,           h),          # top-left corner of rectangle
        (-w,          -h + cutout), # bottom-left cutout end
    ]
    
    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997616/gpt_generated.stl")