
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    length = 0.982759
    width = 0.124138
    height = 0.827586

    # Small cutout dimensions
    cutout_length = 0.444828
    cutout_width = width  # same width as main rectangle

    # The remaining middle section length
    # Total length = 0.982759
    # Two cutouts of 0.444828 each = 0.889656
    # Middle section = 0.982759 - 0.889656 = 0.093103

    # Build the profile as a polygon
    # Starting from bottom-left corner, going clockwise
    # The shape is a rectangle with bottom-left and bottom-right corners cut out
    # 
    # After cutting bottom-left (0 to 0.444828) and bottom-right (0.537931 to 0.982759)
    # the remaining bottom is from x=0.444828 to x=0.537931
    #
    # Points (starting bottom-left, going counter-clockwise for CadQuery):
    # The cutouts remove the bottom portions, leaving a T-like or bridge shape
    # 
    # Let's define the shape with the cutouts at bottom-left and bottom-right:
    # The shape looks like a rectangle with two rectangular notches cut from the bottom

    # Using polyline to define the cross-section
    # Coordinates (x, y) where x is along length, y is along width
    # Bottom of main rect is at y=0, top at y=width
    # Left cutout: x from 0 to cutout_length, y from 0 to width (removed)
    # Right cutout: x from (length - cutout_length) to length, y from 0 to width (removed)
    # Middle bottom: x from cutout_length to (length - cutout_length)

    cl = cutout_length  # 0.444828
    mid_start = cl
    mid_end = length - cl  # 0.982759 - 0.444828 = 0.537931

    # Profile points (closed polygon, counter-clockwise when viewed from +Z)
    pts = [
        (mid_start, 0),       # bottom-left of middle section
        (mid_end, 0),         # bottom-right of middle section
        (mid_end, width),     # top-right of middle section (but continues to full top)
        # Wait, the top is continuous across the full length
        # Let me reconsider: the cutouts are at bottom corners
        # So the full top edge goes from x=0 to x=length
        # The bottom only exists in the middle
    ]

    # Correct profile:
    # Start at (mid_start, 0), go right to (mid_end, 0)
    # Go up to (mid_end, width)
    # Go right to (length, width)  -- top right corner
    # Go... wait, the top is full width
    # Actually the shape: full rectangle top, with bottom corners cut out

    pts = [
        (mid_start, 0),       # bottom-left of middle bottom
        (mid_end, 0),         # bottom-right of middle bottom
        (mid_end, width),     # inner right step
        (length, width),      # top-right corner
        (length, width),      # same point - need to think differently
    ]

    # Let me use a cleaner approach with the full outline:
    pts = [
        (mid_start, 0),        # 1: bottom of middle, left side
        (mid_end, 0),          # 2: bottom of middle, right side
        (mid_end, width),      # 3: step up on right
        (length, width),       # 4: top-right corner
        (length, width),       # duplicate - skip
    ]

    # Full outline of the shape (no duplicate points):
    pts = [
        (mid_start, 0),        # bottom-left of middle
        (mid_end, 0),          # bottom-right of middle
        (mid_end

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00984234/gpt_generated.stl")