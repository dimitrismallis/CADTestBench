
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    length = 1.5
    width = 0.413793
    height = 0.031034

    # Cutout dimensions
    cutout_length = (length - 1.28276) / 2  # = 0.10862
    cutout_width = width - 0.31034           # = 0.103453

    fillet_radius = 0.025

    # Create the main rectangular plate
    base = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
    )

    # The cutouts are placed symmetrically at the left and right ends
    # aligned with the edges of the main rectangle.
    # Each cutout is at the ends (along X) and aligned with one edge (along Y).

    # Cutout center positions:
    # Along X: from the edge inward by cutout_length/2
    #   left cutout center x = -length/2 + cutout_length/2
    #   right cutout center x = length/2 - cutout_length/2
    # Along Y: aligned with one edge of the main rectangle
    #   cutout center y = -width/2 + cutout_width/2  (bottom edge)
    #   or top edge: width/2 - cutout_width/2

    cx_left = -length / 2 + cutout_length / 2
    cx_right = length / 2 - cutout_length / 2
    cy = -width / 2 + cutout_width / 2  # aligned with bottom edge

    def make_cutout_sketch(cx, cy):
        # Create a rounded rectangle sketch for the cutout
        # The fillet is on the two corners corresponding to the longer edge
        # (the corners away from the plate edge)
        # We'll build the cutout as a box then fillet specific edges

        half_cl = cutout_length / 2
        half_cw = cutout_width / 2

        # Build cutout solid
        cutout = (
            cq.Workplane("XY")
            .box(cutout_length, cutout_width, height, centered=True)
            .translate((cx, cy, 0))
        )
        return cutout

    # Create left cutout
    left_cutout_solid = make_cutout_sketch(cx_left, cy)
    right_cutout_solid = make_cutout_sketch(cx_right, cy)

    # Fillet the inner corners (away from the plate edges)
    # For the left cutout: the inner corner is at the right side (+X) of the cutout
    # For the right cutout: the inner corner is at the left side (-X) of the cutout
    # We'll fillet edges along Z direction at those corners

    # Apply fillets by selecting vertical edges on the inner side
    # Left cutout: inner corners are at x = cx_left + cutout_length/2, y = cy ± cutout_width/2
    # Right cutout: inner corners are at x = cx_right - cutout_length/2, y = cy ± cutout_width/2

    # We'll use a different approach: create the rounded cutout profile using 2D sketch
    def make_rounded_cutout(cx, cy, inner_side):
        """
        inner_side: 'right' means the fillet is on the right corners (+X side)
                    'left' means the fillet is on the left corners (-X side)
        """
        half_cl = cutout_length / 2
        half_cw = cutout_width / 2
        r = fillet_radius

        # Define corners of the rectangle (local coords, centered at origin)
        # Going around: bottom-left, bottom-right, top-right, top-left
        bl = (-half_cl, -half_cw)
        br = (half_cl, -half_cw)
        tr = (half_cl, half_cw)
        tl = (-half_cl, half_cw)

        if inner_side

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998088/gpt_generated.stl")