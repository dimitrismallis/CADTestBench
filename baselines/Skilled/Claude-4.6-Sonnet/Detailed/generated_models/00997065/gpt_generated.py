
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    sq_length = 1.1056      # square length (X direction)
    sq_width  = 1.22951     # square width (Y direction)

    rect_length = 1.76342   # rectangle length (Y direction, vertical)
    rect_width  = 0.368852  # rectangle width (X direction, horizontal)
    # rect_height (extrusion) = 2 * rect_width
    extrude_depth = 0.122951

    # The square is centered at origin.
    # Square half-extents:
    sq_hx = sq_length / 2.0   # half in X
    sq_hy = sq_width  / 2.0   # half in Y

    # Each small rectangle is centered along the horizontal centerline (Y=0)
    # and attached to the left/right edges of the square.
    # Rectangle half-extents:
    rect_hx = rect_width  / 2.0   # half-width in X
    rect_hy = rect_length / 2.0   # half-length in Y

    # The rectangles extend outward from the square edges:
    # Right rectangle: X from sq_hx to sq_hx + rect_width
    # Left rectangle:  X from -sq_hx - rect_width to -sq_hx

    # Build the profile as a closed wire using line segments.
    # We'll trace the outline counter-clockwise starting from bottom-left corner
    # of the left rectangle.

    # Key X coordinates:
    x_left_outer  = -(sq_hx + rect_width)
    x_left_inner  = -sq_hx
    x_right_inner =  sq_hx
    x_right_outer =  sq_hx + rect_width

    # Key Y coordinates:
    y_rect_bot = -rect_hy   # bottom of rectangles
    y_rect_top =  rect_hy   # top of rectangles
    y_sq_bot   = -sq_hy     # bottom of square
    y_sq_top   =  sq_hy     # top of square

    # Trace the outline (clockwise when viewed from +Z, which CadQuery handles fine):
    # Start at bottom-left of left rectangle and go clockwise:
    points = [
        (x_left_outer,  y_rect_bot),   # 1: bottom-left of left rect
        (x_left_inner,  y_rect_bot),   # 2: bottom-right of left rect / left edge of square (rect level)
        (x_left_inner,  y_sq_bot),     # 3: bottom-left of square
        (x_right_inner, y_sq_bot),     # 4: bottom-right of square
        (x_right_inner, y_rect_bot),   # 5: bottom-left of right rect
        (x_right_outer, y_rect_bot),   # 6: bottom-right of right rect
        (x_right_outer, y_rect_top),   # 7: top-right of right rect
        (x_right_inner, y_rect_top),   # 8: top-left of right rect
        (x_right_inner, y_sq_top),     # 9: top-right of square
        (x_left_inner,  y_sq_top),     # 10: top-left of square
        (x_left_inner,  y_rect_top),   # 11: top-right of left rect
        (x_left_outer,  y_rect_top),   # 12: top-left of left rect
    ]

    # Build the wire using the Fluent API
    wp = cq.Workplane("XY")

    # Start at first point
    wp = wp.moveTo(points[0][0], points[0][1])

    # Draw lines to each subsequent point
    for pt in points[1:]:
        wp = wp.lineTo(pt[0], pt[1])

    # Close the wire back

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997065/gpt_generated.stl")