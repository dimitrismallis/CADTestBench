
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer trapezoid dimensions
    length = 0.75
    width = 0.340821
    height = 0.031444
    right_margin = 0.16366
    left_margin = 0.117823

    # Define outer trapezoid vertices
    # Bottom edge: full length along X
    # Top edge: inset by left_margin on left and right_margin on right
    outer_pts = [
        (0, 0),
        (length, 0),
        (length - right_margin, width),
        (left_margin, width),
    ]

    # Inner trapezoid (hole) with offset
    offset = 0.047166

    # Compute inset trapezoid
    # Bottom edge inset by offset on both sides
    # Top edge inset by offset on both sides
    # We need to compute the inset polygon properly
    # The trapezoid has 4 sides; we'll compute an inset version

    # For simplicity, compute the inner trapezoid by offsetting each edge inward
    # Bottom: y=0, move up by offset
    # Top: y=width, move down by offset
    # Left side: line from (0,0) to (left_margin, width)
    # Right side: line from (length, 0) to (length - right_margin, width)

    # At y = offset (bottom inner edge):
    # Left x: interpolate left side at y=offset
    # Left side goes from (0,0) to (left_margin, width)
    # x = left_margin * (y / width)
    # Right side goes from (length, 0) to (length - right_margin, width)
    # x = length - right_margin * (y / width)

    # But we also need to offset the left and right slanted sides inward
    # Let's compute the inset properly using the angle of each side

    # Left slanted side direction vector: (left_margin, width)
    # Normal (inward, pointing right): (width, -left_margin) normalized
    left_dx = left_margin
    left_dy = width
    left_len = math.sqrt(left_dx**2 + left_dy**2)
    left_normal = (left_dy / left_len, -left_dx / left_len)  # inward normal (pointing right/inward)

    # Right slanted side direction vector: (-right_margin, width) (going from bottom-right to top-right)
    right_dx = -right_margin
    right_dy = width
    right_len = math.sqrt(right_dx**2 + right_dy**2)
    right_normal = (-right_dy / right_len, right_dx / right_len)  # inward normal (pointing left/inward)

    # Bottom edge normal: (0, 1) - pointing up (inward)
    # Top edge normal: (0, -1) - pointing down (inward)

    # Offset each edge line by offset in the inward normal direction
    # Bottom edge: y = 0, offset to y = offset
    # Top edge: y = width, offset to y = width - offset
    # Left edge: ax + by = c, offset inward
    # Right edge: ax + by = c, offset inward

    # Left edge line: passes through (0,0) with direction (left_margin, width)
    # Line equation: width*x - left_margin*y = 0
    # Inward normal direction: (width, -left_margin)/left_len
    # Offset line: width*x - left_margin*y = offset * left_len

    # Right edge line: passes through (length, 0) with direction (-right_margin, width)
    # Line equation: width*x + right_margin*y = width*length
    # Inward normal direction: (-width, right_margin)/right_len ... let me recalculate
    # Direction: (-right_margin, width), normal pointing inward (left): (-width, -right_margin)/right_len
    # Actually: normal to (-right_margin, width) pointing inward is

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00985482/gpt_generated.stl")