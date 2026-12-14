
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    circle_diameter = 0.358436
    circle_radius = circle_diameter / 2

    rect_width = 0.192347       # width of the rectangle (thin dimension)
    rect_length = 0.592709      # length of the rectangle (long dimension)
    rect_height_factor = 7
    rect_height = rect_height_factor * rect_length  # height ~ 7 * length

    overlap = 0.02193           # how much the rectangle overlaps into the circle

    hole_diameter = 0.052367
    hole_radius = hole_diameter / 2
    hole_from_top = 0.048552    # distance from top edge of rectangle to hole center

    extrude_depth = 0.029536

    # --- Layout ---
    # The circle is centered at origin.
    # The rectangle extends upward from the top of the circle,
    # overlapping by 'overlap' units into the circle.

    # Rectangle bottom y: top of circle minus overlap
    rect_bottom_y = circle_radius - overlap
    rect_top_y = rect_bottom_y + rect_height

    # Rectangle is centered on X axis
    rect_left_x = -rect_width / 2
    rect_right_x = rect_width / 2

    # Hole center position
    hole_center_x = 0
    hole_center_y = rect_top_y - hole_from_top

    # --- Build the profile using Sketch API ---
    # We'll build the combined closed profile:
    # 1. The bulb circle at the bottom
    # 2. The rectangle stem going up
    # 3. A small hole near the top of the rectangle

    # Strategy: Create the bulb + stem as a union, then cut the hole.
    # Use the Fluent API with boolean operations.

    # Create the circular bulb
    bulb = cq.Workplane("XY").circle(circle_radius).extrude(extrude_depth)

    # Create the rectangular stem
    # The stem is centered at x=0, and spans from rect_bottom_y to rect_top_y
    stem_center_x = 0
    stem_center_y = rect_bottom_y + rect_height / 2

    stem = (
        cq.Workplane("XY")
        .center(stem_center_x, stem_center_y)
        .rect(rect_width, rect_height)
        .extrude(extrude_depth)
    )

    # Union bulb and stem
    body = bulb.union(stem)

    # Create the small hole near the top of the rectangle
    hole = (
        cq.Workplane("XY")
        .center(hole_center_x, hole_center_y)
        .circle(hole_radius)
        .extrude(extrude_depth)
    )

    # Cut the hole from the body
    final_result = body.cut(hole)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998074/gpt_generated.stl")