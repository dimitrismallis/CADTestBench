
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define base rectangle dimensions
    height = 20.0
    width = height * 3  # width is 3x height => 60mm x 20mm

    # Cutout dimensions
    cutout_height = height / 2  # cutout height (centered on edge)
    right_cutout_width = 5.0
    left_cutout_width = right_cutout_width * 3  # left is 3x longer => 15mm

    extrude_depth = 5.0

    # Build the profile using a 2D sketch with cutouts on left and right edges
    # Base rectangle centered at origin: x in [-30, 30], y in [-10, 10]
    half_w = width / 2   # 30
    half_h = height / 2  # 10
    cut_h = cutout_height / 2  # half of cutout height = 5

    # Left cutout: on the left edge (x = -30), cuts inward to the right
    # Right cutout: on the right edge (x = 30), cuts inward to the left
    # We'll build the profile as a closed polygon

    # Vertices going counter-clockwise starting from bottom-left corner:
    # Bottom-left -> bottom-right -> right cutout bottom -> right cutout inner ->
    # right cutout top -> top-right -> top-left -> left cutout top ->
    # left cutout inner -> left cutout bottom -> back to bottom-left

    lc_w = left_cutout_width   # 15mm deep into the rectangle from left
    rc_w = right_cutout_width  # 5mm deep into the rectangle from right

    pts = [
        # Start bottom-left, go clockwise
        (-half_w, -half_h),                        # bottom-left
        (half_w, -half_h),                         # bottom-right
        (half_w, -cut_h),                          # right edge, below right cutout
        (half_w - rc_w, -cut_h),                   # right cutout bottom-inner
        (half_w - rc_w, cut_h),                    # right cutout top-inner
        (half_w, cut_h),                           # right edge, above right cutout
        (half_w, half_h),                          # top-right
        (-half_w, half_h),                         # top-left
        (-half_w, cut_h),                          # left edge, above left cutout
        (-half_w + lc_w, cut_h),                   # left cutout top-inner
        (-half_w + lc_w, -cut_h),                  # left cutout bottom-inner
        (-half_w, -cut_h),                         # left edge, below left cutout
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00999126/gpt_generated.stl")