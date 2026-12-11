
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_width = 0.75       # width of rectangle
    rect_height = 0.75      # height/length of rectangle
    semicircle_diameter = 0.75
    semicircle_radius = semicircle_diameter / 2  # 0.375
    extrude_height = 0.16071

    # Hole parameters
    hole_diameter = 0.267857  # ~1/4 of semicircle diameter (0.75/4 * some factor, as given)
    hole_radius = hole_diameter / 2

    # Build the U-shaped (rectangle + semicircle at bottom) profile
    # The rectangle sits on top, the semicircle is attached at the bottom center.
    # Rectangle: width=0.75, height=0.75, centered horizontally at x=0
    # Rectangle spans x: -0.375 to 0.375, y: 0 to 0.75
    # Semicircle: centered at (0, 0), radius=0.375, bottom half (y <= 0)

    # We'll draw the profile as a closed wire:
    # Start at top-left corner of rectangle, go clockwise:
    # (-0.375, 0.75) -> (0.375, 0.75) -> (0.375, 0) -> semicircle from (0.375,0) to (-0.375,0) -> back to start

    half_w = rect_width / 2   # 0.375
    top_y = rect_height        # 0.75
    bottom_y = 0.0

    # The semicircle center is at (0, 0), radius = half_w = 0.375
    # It goes from (0.375, 0) around the bottom to (-0.375, 0)
    # The midpoint of the arc (bottom of semicircle) is at (0, -0.375)

    profile = (
        cq.Workplane("XY")
        .moveTo(-half_w, bottom_y)
        .lineTo(-half_w, top_y)
        .lineTo(half_w, top_y)
        .lineTo(half_w, bottom_y)
        # Semicircle arc from (0.375, 0) to (-0.375, 0) going through (0, -0.375)
        .threePointArc((0, -semicircle_radius), (-half_w, bottom_y))
        .close()
    )

    # Extrude the profile
    tag_body = profile.extrude(extrude_height)

    # The center of the semicircle is at (0, 0) in XY plane
    # Make a circular cutout at the center of the semicircle
    # The hole goes through the full extrude height
    result = (
        tag_body
        .faces(">Z")
        .workplane()
        .moveTo(0, 0)
        .circle(hole_radius)
        .cutBlind(-extrude_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00031303/gpt_generated.stl")