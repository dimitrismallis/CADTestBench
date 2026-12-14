
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    length = 100  # longer side (along X)
    width = 60    # shorter side (along Y)
    height = 20   # extrusion height

    # Semi-circle radius (fits within the width)
    radius = width / 2  # 30mm

    # Create the base rectangular box
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Create the semi-circular cutout on the top face
    # The flat edge of the semi-circle lies on the longer side (one of the edges along X)
    # We place the semi-circle centered on the right face (x = length/2),
    # with the flat edge along that side and the arc extending inward.
    # 
    # The flat edge is on the longer side (length direction, i.e., the edge at y = -width/2 or y = +width/2).
    # We'll place it on the front face (y = -width/2), arc extending inward (+Y direction).

    # Work on the top face, place semi-circle with flat edge on the front long edge
    cutout = (
        cq.Workplane("XY")
        .workplane(offset=height)  # top face
        # Center of the flat edge is at (0, -width/2) = (0, -30)
        # Semi-circle: flat edge along X at y = -width/2, arc goes inward (positive Y)
        .move(0, -width / 2)
        .sketch()
        .arc((radius, -width / 2), (0, -width / 2 + radius), (-radius, -width / 2))
        .close()
        .finalize()
        .extrude(-height, combine=False)
    )

    # Alternative approach: build semi-circle path manually using 3-point arc
    # Use a wire/face approach for the semi-circle cutout

    # Let's use a cleaner approach with cadquery's 2D sketch tools
    # Semi-circle centered at (0, -width/2) on the XY plane (top face)
    # flat edge along X axis at y = -width/2, bulging toward +Y

    semi_circle_cutout = (
        cq.Workplane("XY")
        .workplane(offset=0)
        # Draw semi-circle: start at (-radius, -width/2), arc through (0, -width/2+radius), end at (radius, -width/2)
        # then close with a line back
        .moveTo(-radius, -width / 2)
        .threePointArc((0, -width / 2 + radius), (radius, -width / 2))
        .close()
        .extrude(height)
    )

    # Subtract the semi-circle from the base rectangle
    result = base.cut(semi_circle_cutout)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00995759/gpt_generated.stl")