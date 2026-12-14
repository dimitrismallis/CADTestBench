
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the mountain profile as three connected triangles
    # Center triangle: equilateral triangle
    # Side triangles: acute-angled scalene triangles

    # Parameters
    center_base = 60.0       # base width of center equilateral triangle
    depth = 40.0             # extrusion depth

    # Center equilateral triangle
    # Height of equilateral triangle with base = center_base
    center_height = center_base * math.sqrt(3) / 2  # ~51.96mm

    # Side triangles (acute-angled scalene)
    side_base = 50.0         # base width of each side triangle
    side_height = 35.0       # height of side triangles (less than center, different proportions)

    # Build the profile points (2D polygon)
    # The base runs along the X-axis
    # Center triangle spans from -center_base/2 to +center_base/2
    # Left triangle spans from -(center_base/2 + side_base) to -center_base/2
    # Right triangle spans from +center_base/2 to +(center_base/2 + side_base)

    cx_left  = -center_base / 2
    cx_right = +center_base / 2

    left_outer  = cx_left  - side_base
    right_outer = cx_right + side_base

    # Peak of center equilateral triangle (centered at x=0)
    center_peak_x = 0.0
    center_peak_y = center_height

    # Peaks of side triangles
    # Left side triangle: base from left_outer to cx_left, peak somewhere above
    # Make it scalene & acute: peak not centered, shifted inward
    left_peak_x  = cx_left  - side_base * 0.35   # shifted toward center
    left_peak_y  = side_height

    # Right side triangle: mirror of left
    right_peak_x = cx_right + side_base * 0.35
    right_peak_y = side_height

    # Define the closed 2D profile polygon (counter-clockwise)
    # Starting from bottom-left corner, going around
    points = [
        (left_outer,  0.0),          # bottom-left corner
        (cx_left,     0.0),          # junction left-center (bottom)
        (cx_right,    0.0),          # junction center-right (bottom)
        (right_outer, 0.0),          # bottom-right corner
        (right_peak_x, right_peak_y),# right mountain peak
        (cx_right,    0.0),          # back to junction (we need to trace the outline)
        (center_peak_x, center_peak_y), # center mountain peak
        (cx_left,     0.0),          # back to left junction
        (left_peak_x, left_peak_y),  # left mountain peak
    ]

    # The above has repeated points which won't work cleanly.
    # Instead, trace the outer silhouette properly:
    # Bottom-left -> left peak -> center-left junction -> center peak ->
    # center-right junction -> right peak -> bottom-right -> bottom-left

    profile_points = [
        (left_outer,   0.0),           # 0: bottom-left
        (left_peak_x,  left_peak_y),   # 1: left peak
        (cx_left,      0.0),           # 2: valley between left and center
        (center_peak_x, center_peak_y),# 3: center peak
        (cx_right,     0.0),           # 4: valley between center and right
        (right_peak_x, right_peak_y),  # 5: right peak
        (right_outer,  0.0),           # 6: bottom-right
    ]

    # Create the 2D profile using a polyline and close it
    result = (
        cq.Workplane("XY")
        .polyline(profile_points)
        

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00671898/gpt_generated.stl")