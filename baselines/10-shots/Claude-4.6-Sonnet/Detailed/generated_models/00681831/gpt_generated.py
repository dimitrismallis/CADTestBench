
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    diameter = 0.955953
    radius = diameter / 2
    width = 0.295686
    base_length = 0.163062
    top_length = base_length  # isosceles trapezium with equal base and top
    offset = 0.698688
    trap_height = diameter - offset  # height of the trapezium cutout

    # The trapezium is cut from the top of the circle
    # Top of circle is at y = radius
    # Trapezium bottom is at y = radius - trap_height
    # Trapezium top is at y = radius (the top of the circle)

    trap_top_y = radius
    trap_bottom_y = radius - trap_height

    half_top = top_length / 2
    half_base = base_length / 2

    # Create the 2D profile: circle with trapezoid cut out from top
    # We'll use a wire/face approach
    # Draw the circle, then subtract the trapezoid

    # Circle face
    circle = cq.Workplane("XY").circle(radius)

    # Trapezoid vertices (isosceles, centered on Y axis at top of circle)
    # Bottom of trapezoid (wider base at bottom): half_base wide
    # Top of trapezoid (narrower top at top): half_top wide
    # Since base_length == top_length, it's actually a rectangle
    trap_pts = [
        (-half_base, trap_bottom_y),
        (half_base, trap_bottom_y),
        (half_top, trap_top_y),
        (-half_top, trap_top_y),
    ]

    # Create the trapezoid as a polygon
    trapezoid = (
        cq.Workplane("XY")
        .polyline(trap_pts)
        .close()
    )

    # Build the profile by cutting trapezoid from circle
    # Use 2D face operations
    circle_face = cq.Workplane("XY").circle(radius).extrude(width)
    trap_solid = (
        cq.Workplane("XY")
        .polyline(trap_pts)
        .close()
        .extrude(width)
    )

    result = circle_face.cut(trap_solid)

    # Translate: (0, width/2, -0.272116)
    result = result.translate((0, width / 2, -0.272116))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681831/gpt_generated.stl")