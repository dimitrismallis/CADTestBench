
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the side length of the equilateral triangle
    side = 60.0  # mm
    
    # Semicircle diameter = 2/3 of side length
    semi_diameter = (2.0 / 3.0) * side
    semi_radius = semi_diameter / 2.0
    
    # Extrusion depth
    depth = 10.0  # mm
    
    # Equilateral triangle pointing downwards
    # The triangle has one vertex at the bottom and two at the top
    # Height of equilateral triangle
    h = side * math.sqrt(3) / 2.0
    
    # Vertices of equilateral triangle pointing downward:
    # Top-left, Top-right, Bottom (apex pointing down)
    top_left  = (-side / 2.0,  h / 3.0 * 2)   # top-left vertex (2/3 h from bottom)
    top_right = ( side / 2.0,  h / 3.0 * 2)   # top-right vertex
    bottom    = ( 0.0,        -h / 3.0)        # bottom apex (1/3 h from bottom)
    
    # The centroid is at (0, 0) with this arrangement:
    # centroid_y = (top_left[1] + top_right[1] + bottom[1]) / 3
    #            = (2h/3 + 2h/3 - h/3) / 3 = (3h/3)/3 = h/3... let me recalculate
    
    # Let's place centroid at origin:
    # For equilateral triangle pointing down:
    # bottom vertex at (0, -h*2/3) ... no
    # centroid divides median in 2:1 ratio
    # Place bottom vertex at (0, -h*2/3), top edge at y = h/3
    
    bottom    = (0.0,          -h * 2.0 / 3.0)
    top_left  = (-side / 2.0,  h / 3.0)
    top_right = ( side / 2.0,  h / 3.0)
    
    # The semicircular cutout is at the bottom corner (apex pointing down)
    # The semicircle cuts into the triangle from the bottom vertex
    # It should be centered at the bottom vertex, cutting upward into the triangle
    # The flat edge of the semicircle is horizontal, and the curved part faces down/outward
    # Actually: cutout from the bottom corner means the arc removes material at that corner
    
    # The bottom corner is at (0, bottom[1])
    # The semicircle center is at the bottom vertex, flat side facing up (into the triangle)
    # We'll place the semicircle center at the bottom vertex
    # The flat diameter is horizontal, arc curves downward (outside triangle = cutout shape)
    
    # Build the profile using a wire/face approach with points and arcs
    # Strategy: build the outline of the triangle with the semicircular notch at the bottom
    
    # The semicircle at the bottom: center at bottom vertex
    # flat chord is horizontal at y = bottom[1], from (-semi_radius, bottom[1]) to (semi_radius, bottom[1])
    # The arc goes downward (away from triangle interior)
    # But since we're cutting OUT from the triangle, the boundary goes:
    # from left side of chord, arc curves DOWN and around, to right side of chord
    
    # Points on the profile (going clockwise or counterclwise):
    # Start at top_left, go to top_right (top edge)
    # Go down right side to the point where semicircle meets right edge
    # Arc around the bottom (semicircle cutout)
    # Go up left side back to top_left
    
    # The semicircle chord endpoints on the triangle edges:
    # The bottom vertex is at (0, bottom[1])
    # The left edge goes from bottom to top_left
    # The right edge goes

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998714/gpt_generated.stl")