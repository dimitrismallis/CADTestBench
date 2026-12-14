
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    tag_width = 40.0
    tag_height = 60.0
    tag_thickness = 3.0
    corner_radius = tag_width / 2  # Full rounding at top (semicircle)
    hole_diameter = 5.0
    hole_offset_from_top = 8.0  # Distance from top center to hole center

    # --- Build the tag profile using a 2D sketch ---
    # We'll construct the tag shape:
    # - Bottom: flat rectangle base
    # - Top: fully rounded (semicircular) top
    # The overall shape: rectangle with a semicircular top

    # The tag will be centered at origin in XY plane
    # Total height = rectangular portion + semicircle radius
    rect_height = tag_height - corner_radius  # height of the rectangular portion

    tag = (
        cq.Workplane("XY")
        .moveTo(-tag_width / 2, -tag_height / 2)           # bottom-left
        .lineTo(tag_width / 2, -tag_height / 2)            # bottom-right
        .lineTo(tag_width / 2, tag_height / 2 - corner_radius)  # right side up to arc start
        .threePointArc(
            (0, tag_height / 2),                           # top center (arc midpoint)
            (-tag_width / 2, tag_height / 2 - corner_radius)  # left arc end
        )
        .lineTo(-tag_width / 2, -tag_height / 2)           # left side back to bottom
        .close()
        .extrude(tag_thickness)
    )

    # --- Circular hole near the top, centered ---
    # Hole center: at x=0, y = (tag_height/2 - hole_offset_from_top)
    hole_y = tag_height / 2 - hole_offset_from_top

    tag = (
        tag
        .faces(">Z")
        .workplane()
        .moveTo(0, hole_y)
        .circle(hole_diameter / 2)
        .cutThruAll()
    )

    return tag

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670266/gpt_generated.stl")