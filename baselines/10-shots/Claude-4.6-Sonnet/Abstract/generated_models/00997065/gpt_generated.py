
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    square_size = 40.0       # Square side length
    rect_width = 6.0         # Width of small rectangles (protrusion depth)
    rect_height = 12.0       # Height of rectangles = 2 * width
    extrude_depth = 5.0      # Small extrusion depth

    half_sq = square_size / 2.0
    half_rw = rect_width / 2.0
    half_rh = rect_height / 2.0

    # Define the closed profile as a polygon (list of 2D points)
    # Starting from bottom-left corner, going clockwise:
    # Bottom-left -> Bottom-right -> right side with rectangle protrusion -> Top-right -> Top-left -> left side with rectangle protrusion

    points = [
        # Bottom-left corner
        (-half_sq, -half_sq),
        # Bottom-right corner
        ( half_sq, -half_sq),
        # Right side: go up to bottom of right rectangle
        ( half_sq, -half_rh),
        # Right rectangle protrusion (extends to the right)
        ( half_sq + rect_width, -half_rh),
        ( half_sq + rect_width,  half_rh),
        ( half_sq,  half_rh),
        # Continue up to top-right corner
        ( half_sq,  half_sq),
        # Top-left corner
        (-half_sq,  half_sq),
        # Left side: go down to top of left rectangle
        (-half_sq,  half_rh),
        # Left rectangle protrusion (extends to the left)
        (-half_sq - rect_width,  half_rh),
        (-half_sq - rect_width, -half_rh),
        (-half_sq, -half_rh),
        # Back to bottom-left corner (closed)
    ]

    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997065/gpt_generated.stl")