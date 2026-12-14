
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_width = 1.30586
    rect_height = 0.616516
    total_height = 1.25576
    tri_height = total_height - rect_height  # height of triangle on top
    corner_base = 0.019678
    corner_height = 0.101205
    extrude_depth = 0.023051

    # The pentagon-like shape:
    # Rectangle bottom-left corner at (-rect_width/2, 0), bottom-right at (rect_width/2, 0)
    # Top of rectangle at y = rect_height
    # Triangle apex at (0, total_height)
    # Cut small triangles from bottom corners

    half_w = rect_width / 2.0

    # Define the polygon vertices (counter-clockwise)
    # Start from bottom-left, going clockwise or counter-clockwise
    # Bottom edge: from left to right, with corner cuts
    # Bottom-left corner cut: removes a triangle with base=corner_base (along x) and height=corner_height (along y)
    # Bottom-right corner cut: same

    # Vertices of the shape:
    # Bottom-left area: instead of (-half_w, 0), we cut a triangle
    #   The cut removes the corner, so we go:
    #   (-half_w, corner_height) -> (-half_w + corner_base, 0) along the bottom
    # Bottom-right area:
    #   (half_w - corner_base, 0) -> (half_w, corner_height)
    # Then up the right side to top-right of rectangle
    # Then triangle apex
    # Then down left side

    pts = [
        (-half_w, corner_height),           # left side, after corner cut
        (-half_w + corner_base, 0.0),       # bottom-left cut point
        (half_w - corner_base, 0.0),        # bottom-right cut point
        (half_w, corner_height),            # right side, after corner cut
        (half_w, rect_height),              # top-right of rectangle
        (0.0, total_height),                # apex of triangle
        (-half_w, rect_height),             # top-left of rectangle
    ]

    # Create the 2D sketch and extrude
    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    # Rotate -90 degrees around Z-axis
    result = result.rotate((0, 0, 0), (0, 0, 1), -90)

    # Translate to position center at approximately (0.605354, -0.75, 0)
    # The current centroid of the shape needs to be moved
    # The shape centroid in XY before rotation:
    # x_center ≈ 0, y_center ≈ total_height/2 ≈ 0.62788
    # z_center ≈ extrude_depth/2 ≈ 0.011526
    # After -90 deg rotation around Z: (x,y) -> (y, -x)
    # So centroid goes to (0.62788, 0, 0.011526)
    # We want center at (0.605354, -0.75, 0)
    # Translation needed: (0.605354 - 0.62788, -0.75 - 0, 0 - 0.011526)
    # ≈ (-0.022526, -0.75, -0.011526)

    # Actually let's just translate to the desired position directly
    # by computing the offset needed
    
    # Shape bounding box center before rotation (approx):
    # x: 0, y: total_height/2, z: extrude_depth/2
    cx_before = 0.0
    cy_before = total_height / 2.0
    cz_before = extr

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997616/gpt_generated.stl")