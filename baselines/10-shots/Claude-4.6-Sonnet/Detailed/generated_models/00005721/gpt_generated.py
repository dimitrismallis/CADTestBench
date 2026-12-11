
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Triangle dimensions
    length = 1.5
    width = 0.73113
    depth = 0.00472

    # Define an obtuse scalene triangle with one angle facing upward
    # Place vertices so the triangle is centered at origin
    # Bottom edge along X, apex pointing upward (+Y direction)
    
    # Vertices of the triangle:
    # To make it scalene and obtuse, offset the apex horizontally
    # Bottom-left, bottom-right, and apex (pointing up)
    
    # Bottom edge spans the full length, centered on X axis
    x_left = -length / 2
    x_right = length / 2
    y_bottom = -width / 3  # shift down so centroid is near origin
    
    # Apex pointing upward, offset to make it scalene/obtuse
    apex_x = -length * 0.25  # offset to create scalene/obtuse triangle
    apex_y = y_bottom + width
    
    # Center the triangle by computing centroid and offsetting
    centroid_x = (x_left + x_right + apex_x) / 3
    centroid_y = (y_bottom + y_bottom + apex_y) / 3
    
    # Adjust vertices to center at origin
    v1 = (x_left - centroid_x, y_bottom - centroid_y)
    v2 = (x_right - centroid_x, y_bottom - centroid_y)
    v3 = (apex_x - centroid_x, apex_y - centroid_y)
    
    # Create the triangle as a closed polygon
    result = (
        cq.Workplane("XY")
        .moveTo(v1[0], v1[1])
        .lineTo(v2[0], v2[1])
        .lineTo(v3[0], v3[1])
        .close()
        .extrude(depth)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00005721/gpt_generated.stl")