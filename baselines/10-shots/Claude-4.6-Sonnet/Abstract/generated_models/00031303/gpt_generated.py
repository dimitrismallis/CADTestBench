
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Tag dimensions
    rect_width = 40.0      # width of the rectangle
    rect_height = 60.0     # height of the rectangle
    thickness = 5.0        # extrusion thickness

    # The semi-circle is added at the bottom of the rectangle
    # Semi-circle radius = half the rectangle width
    semi_radius = rect_width / 2.0  # 20mm

    # Hole diameter = 1/4 of semi-circle diameter
    # semi-circle diameter = 2 * semi_radius = 40mm
    # hole diameter = 40 / 4 = 10mm => hole radius = 5mm
    hole_radius = semi_radius / 2.0  # 10mm diameter / 2 = 5mm

    # Build the tag profile on the XY plane
    # Rectangle centered at x=0, bottom of rectangle at y=0, top at y=rect_height
    # Semi-circle centered at x=0, y=0 (bottom center of rectangle), extending downward

    # We'll construct the profile using a wire/path approach
    # Points for the outline:
    # Start at top-left corner of rectangle, go clockwise:
    # (-rect_width/2, rect_height) -> top-left
    # ( rect_width/2, rect_height) -> top-right
    # ( rect_width/2, 0)           -> bottom-right of rectangle
    # semi-circle from (rect_width/2, 0) to (-rect_width/2, 0) going downward (center at (0,0))
    # back to (-rect_width/2, 0) -> (-rect_width/2, rect_height)

    half_w = rect_width / 2.0

    # Create the tag shape using a 2D sketch
    tag = (
        cq.Workplane("XY")
        .moveTo(-half_w, rect_height)
        .lineTo(half_w, rect_height)
        .lineTo(half_w, 0)
        .threePointArc((0, -semi_radius), (-half_w, 0))
        .lineTo(-half_w, rect_height)
        .close()
        .extrude(thickness)
    )

    # The center of the semi-circle is at (0, 0) in XY
    # Make a circular cutout at the center of the semi-circle
    # The cutout has the same height (thickness) as the extrusion
    # and diameter = semi_radius / 2 (1/4 of semi-circle diameter)
    # We cut through the full thickness

    tag = (
        tag
        .faces(">Z")
        .workplane()
        .moveTo(0, 0)
        .circle(hole_radius)
        .cutThruAll()
    )

    return tag

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00031303/gpt_generated.stl")