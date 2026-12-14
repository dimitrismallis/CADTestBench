
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 0.848067
    rect_width  = 0.197368
    extrude_h   = 0.05  # thickness of the wrench

    # Circle diameters at each end
    d_small = 0.157782   # smaller end circle diameter
    d_large = 0.196626   # larger end circle diameter
    r_small = d_small / 2
    r_large = d_large / 2

    # Hole diameters
    d_hole_small = 0.094737
    d_hole_large = 0.094737

    # The rectangle spans from x = -rect_length/2 to x = +rect_length/2
    # Centers of the two end circles
    x_small = -rect_length / 2   # left end (smaller circle)
    x_large =  rect_length / 2   # right end (larger circle)

    half_w = rect_width / 2

    # --- Build the 2D profile using a Sketch ---
    # We'll construct the outline as a closed wire:
    # - Two straight lines along the top and bottom of the rectangle
    # - Two arcs (semicircles) at each end replacing the rectangle ends

    # The profile is built in the XY plane.
    # Left end: semicircle of radius r_small centered at (x_small, 0)
    # Right end: semicircle of radius r_large centered at (x_large, 0)
    # Top line: from (x_small, +half_w) to (x_large, +half_w)
    # Bottom line: from (x_large, -half_w) to (x_small, -half_w)

    # Points on the left semicircle (small):
    # Top tangent point: (x_small, +half_w)  -> but we use the actual circle radius
    # We connect the rectangle sides to the circles tangentially.
    # For simplicity, the rectangle width matches the circle chord, so the
    # tangent points are at y = ±half_w on each circle.

    # Left circle top point: (x_small, +half_w)
    # Left circle bottom point: (x_small, -half_w)
    # Left circle leftmost point (midpoint of arc): (x_small - r_small, 0)

    # Right circle top point: (x_large, +half_w)
    # Right circle bottom point: (x_large, -half_w)
    # Right circle rightmost point (midpoint of arc): (x_large + r_large, 0)

    # Build the closed wire using lineTo and threePointArc
    profile = (
        cq.Workplane("XY")
        .moveTo(x_small, half_w)
        # Top straight line to right circle top
        .lineTo(x_large, half_w)
        # Right semicircle (large) going clockwise: top -> rightmost -> bottom
        .threePointArc(
            (x_large + r_large, 0),
            (x_large, -half_w)
        )
        # Bottom straight line back to left circle bottom
        .lineTo(x_small, -half_w)
        # Left semicircle (small) going clockwise: bottom -> leftmost -> top
        .threePointArc(
            (x_small - r_small, 0),
            (x_small, half_w)
        )
        .close()
    )

    # Extrude the profile
    wrench = profile.extrude(extrude_h)

    # --- Add holes ---
    # Hole in the small (left) end
    wrench = (
        wrench
        .faces(">Z")
        .workplane()
        .moveTo(x_small, 0)
        .circle(d_hole_small / 2)
        .cutThruAll()
    )

    # Hole in the large (right) end
    wrench = (
        wrench
        .faces(">

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997229/gpt_generated.stl")