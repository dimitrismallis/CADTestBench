
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side = 0.929516
    height_tri = side * math.sqrt(3) / 2  # equilateral triangle height
    
    # Semicircle diameter = 2/3 * side ≈ 0.619677
    semi_diameter = (2.0 / 3.0) * side  # ≈ 0.619677
    semi_radius = semi_diameter / 2.0
    
    # Define equilateral triangle pointing downwards
    # "Pointing downwards" means the apex is at the bottom, flat edge at top
    # Vertices of equilateral triangle centered at origin, pointing down:
    # Top-left, Top-right, Bottom (apex)
    
    # Center the triangle at origin
    # Top edge is horizontal, apex points down
    top_y = height_tri * 2.0 / 3.0      # centroid to top edge
    bottom_y = -height_tri / 3.0         # centroid to bottom apex (negative = down)
    
    # Actually for pointing downward:
    # top two vertices at y = top_y, bottom vertex at y = bottom_y
    top_left  = (-side / 2.0, top_y)
    top_right = ( side / 2.0, top_y)
    bottom    = (0.0, bottom_y)
    
    # The "bottom corner" is the apex pointing downward at (0, bottom_y)
    # Cut a semicircle from the bottom corner
    # The semicircle is centered at the bottom vertex, cutting into the triangle
    # The flat side of the semicircle faces upward (into the triangle)
    
    # Build the profile using a wire/polygon approach with a cutout
    # We'll create the triangle as a face, then subtract the semicircle
    
    # Create triangle
    triangle = (
        cq.Workplane("XY")
        .moveTo(top_left[0], top_left[1])
        .lineTo(top_right[0], top_right[1])
        .lineTo(bottom[0], bottom[1])
        .close()
        .extrude(0.3)
    )
    
    # Create semicircle cutout at the bottom apex
    # The semicircle should be centered at the bottom apex
    # It cuts into the triangle, so the flat diameter is horizontal
    # and the curved part faces downward (outside the triangle)
    # We need the part that overlaps with the triangle to be removed
    # 
    # The semicircle centered at bottom apex with flat side up:
    # This is the upper half of a circle (y >= bottom_y)
    # which is inside the triangle
    
    cx, cy = bottom[0], bottom[1]
    
    # Create a full cylinder at the bottom apex position and intersect/subtract
    # The semicircle cutout: we want to remove the upper semicircle 
    # (the part inside the triangle) from the bottom corner
    
    # Create a cylinder (full circle extruded) centered at bottom apex
    # then we'll subtract it - but we only want the part inside the triangle removed
    # Since the circle is centered at the apex and radius < triangle dimensions,
    # the intersection with the triangle IS the semicircle (upper half)
    
    cutout = (
        cq.Workplane("XY")
        .moveTo(cx, cy)
        .circle(semi_radius)
        .extrude(0.3)
    )
    
    result = triangle.cut(cutout)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998714/gpt_generated.stl")