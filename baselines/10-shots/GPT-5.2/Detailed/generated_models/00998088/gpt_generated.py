
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Main plate dimensions
    L = 1.5
    W = 0.413793
    H = 0.031034

    # Cutout dimensions from prompt
    cut_L = (L - 1.28276) / 2.0
    cut_W = W - 0.31034

    # Fillet radius for two corners on the long-edge side of each cutout
    r = 0.025

    # Small margin so cutouts are aligned to the long edges (left/right) and centered in width
    # Cutouts occupy the full margin regions at both ends along X.
    x_left = -L / 2.0
    x_right = L / 2.0
    y0 = 0.0

    # Build the base plate centered on origin
    plate = cq.Workplane("XY").box(L, W, H)

    # Helper to create a rounded-2-corners rectangle profile at a given x-position
    # Two rounded corners correspond to the longer edge side (the outer end side of each cutout):
    # - Left cutout: round the two left-side corners
    # - Right cutout: round the two right-side corners
    def cutout_profile(wp: cq.Workplane, x_outer: float, side: str) -> cq.Workplane:
        """
        side: "left" means outer vertical edge is at x_outer = -L/2 (round its two corners)
              "right" means outer vertical edge is at x_outer = +L/2 (round its two corners)
        """
        x_inner = x_outer + cut_L if side == "left" else x_outer - cut_L
        y_top = y0 + cut_W / 2.0
        y_bot = y0 - cut_W / 2.0

        # Draw a 2D wire with only the two corners on the outer vertical edge filleted.
        # Construct by lines + arcs:
        if side == "left":
            # Outer edge at x_outer (left), inner edge at x_inner (right)
            pts = {
                "A": (x_outer, y_bot),   # bottom-left (to be filleted)
                "B": (x_inner, y_bot),   # bottom-right
                "C": (x_inner, y_top),   # top-right
                "D": (x_outer, y_top),   # top-left (to be filleted)
            }

            # Build: start near bottom on outer edge, go around CCW
            # Bottom edge: from (x_outer+r, y_bot) to B
            # Right edge: B to C
            # Top edge: C to (x_outer+r, y_top)
            # Fillet arcs on left side (outer edge) at bottom-left and top-left
            wire = (
                wp
                .moveTo(x_outer + r, y_bot)
                .lineTo(pts["B"][0], pts["B"][1])
                .lineTo(pts["C"][0], pts["C"][1])
                .lineTo(x_outer + r, y_top)
                # arc around top-left corner: from (x_outer+r, y_top) to (x_outer, y_top-r)
                .radiusArc((x_outer, y_top - r), r)
                # left edge straight segment between arcs
                .lineTo(x_outer, y_bot + r)
                # arc around bottom-left corner: to (x_outer+r, y_bot)
                .radiusArc((x_outer + r, y_bot), r)
                .close()
            )
            return wire

        else:
            # Outer edge at x_outer (right), inner edge at x_inner (left)
            pts = {
                "A": (x_inner, y_bot),   # bottom-left
                "B": (x_outer, y_bot),   # bottom-right (to be filleted)
                "C": (x_outer, y_top),   # top-right (to be filleted)
                "D": (x_inner, y_top),   # top-left
            }

            wire = (
                wp
                .moveTo(x_outer - r, y_bot)
                .lineTo(pts["A"][0], pts["A"][1])
                .lineTo(pts["D"][0], pts["D"][1])
                .lineTo(x_outer - r, y_top)
                # arc around top-right corner: to (x_outer, y_top-r)
                .radiusArc((x_outer, y_top - r), r)
                # right edge straight segment between arcs
                .lineTo(x_outer, y_bot + r)
                # arc around bottom-right corner: back to (x_outer-r, y_bot)
                .radiusArc((x_outer - r, y_bot), r)
                .close()
            )
            return wire

    # Create both cutouts on the top face, symmetrically at both ends (aligned with long edges)
    cuts_wp = plate.faces(">Z").workplane()

    left_profile = cutout_profile(cuts_wp, x_left, "left")
    right_profile = cutout_profile(cuts_wp, x_right, "right")

    result = (
        plate
        .cut(left_profile.extrude(-H, combine=False))
        .cut(right_profile.extrude(-H, combine=False))
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998088/gpt_generated.stl")