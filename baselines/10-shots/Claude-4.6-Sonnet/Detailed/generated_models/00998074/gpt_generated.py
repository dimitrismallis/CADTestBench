
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Thermometer dimensions
    circle_diameter = 0.358436
    circle_radius = circle_diameter / 2

    rect_width = 0.192347   # thin dimension (x-direction)
    rect_length = 0.592709  # long dimension (y-direction)
    rect_height_factor = 7
    rect_height = rect_height_factor * rect_length  # extrusion depth is separate; this is the stem length

    # Actually re-reading: length=0.192347, width=0.592709, height~7*width
    # Let me reinterpret: the rectangle has:
    # - width (thin side) = 0.192347
    # - length (long side) = 0.592709 * 7 ≈ 4.149 (height ~7x width)
    # Wait, re-reading again: "length of 0.192347 units, a width of 0.592709 units, and a height that is approximately 7 times its width"
    # So: length=0.192347 (thin), width=0.592709, height=7*0.592709 ≈ 4.149
    # But height here likely means the stem length in 2D sketch (before extrusion)
    
    stem_thin = 0.192347    # thin dimension of rectangle
    stem_wide = 0.592709    # wide dimension... wait this seems odd for a thermometer
    # For a thermometer, the stem should be thin and long
    # Let me use: stem width (narrow) = 0.192347, stem length = 7 * 0.592709
    
    stem_width = 0.192347
    stem_length = 7 * 0.592709  # ~4.149 units tall stem
    
    overlap = 0.02193  # how much the rectangle overlaps into the circle
    
    # Small hole dimensions
    hole_diameter = 0.052367
    hole_radius = hole_diameter / 2
    hole_from_top = 0.048552  # distance from top edge of rectangle
    
    extrude_depth = 0.029536

    # The bulb (circle) is centered at origin
    # The stem (rectangle) sits on top of the bulb, overlapping by 'overlap'
    # Bottom of rectangle is at y = circle_radius - overlap (inside the circle)
    # Top of rectangle is at y = circle_radius - overlap + stem_length

    stem_bottom_y = circle_radius - overlap
    stem_top_y = stem_bottom_y + stem_length
    stem_left_x = -stem_width / 2
    stem_right_x = stem_width / 2

    # Hole center position
    hole_center_x = 0
    hole_center_y = stem_top_y - hole_from_top

    # Build the 2D profile as a compound shape
    # We'll create the bulb circle and stem rectangle as separate shapes and union them
    # Then add the hole

    # Create bulb
    bulb = (
        cq.Workplane("XY")
        .circle(circle_radius)
        .extrude(extrude_depth)
    )

    # Create stem rectangle
    # Rectangle centered at x=0, y = stem_bottom_y + stem_length/2
    stem_center_y = stem_bottom_y + stem_length / 2
    stem = (
        cq.Workplane("XY")
        .center(0, stem_center_y)
        .rect(stem_width, stem_length)
        .extrude(extrude_depth)
    )

    # Union bulb and stem
    thermometer = bulb.union(stem)

    # Create the small hole near the top of the stem
    hole = (
        cq.Workplane("XY")
        .center(hole_center_x, hole_center_y)
        .circle(hole_radius)
        .extrude(extrude_depth)
    )

    # Cut the hole

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998074/gpt_generated.stl")