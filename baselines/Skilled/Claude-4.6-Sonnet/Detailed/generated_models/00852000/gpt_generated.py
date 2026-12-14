
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_size = 0.830095
    outer_height = 0.1703531
    inner_size = 0.676879
    inner_depth = 0.105467
    center_circle_dia = 0.327945
    center_circle_height = 0.105467
    corner_circle_dia = 0.25606
    corner_circle_height = 0.094448

    # Step 1: Create the outer square box
    result = cq.Workplane("XY").rect(outer_size, outer_size).extrude(outer_height)

    # Step 2: Hollow out the inside by cutting a smaller square from the top
    # The inner cut starts from the top face and goes down by inner_depth
    # We cut from the top face downward (keeping the top face intact means we cut blind from top)
    result = (
        result
        .faces(">Z")
        .workplane()
        .rect(inner_size, inner_size)
        .cutBlind(inner_depth)
    )

    # Step 3: Create a small circle centered at the bottom of the square
    # extruded upward by center_circle_height
    center_circle = (
        cq.Workplane("XY")
        .circle(center_circle_dia / 2.0)
        .extrude(center_circle_height)
    )
    result = result.union(center_circle)

    # Step 4: Create four corner circles on top of the square
    # They sit on top of the outer box (at z = outer_height)
    # and are extruded upward by corner_circle_height
    # Symmetrically positioned near each corner
    # Offset from center: place them at +/- offset in X and Y
    offset = (outer_size / 2.0) - (corner_circle_dia / 2.0) * 0.85

    corner_positions = [
        ( offset,  offset),
        (-offset,  offset),
        (-offset, -offset),
        ( offset, -offset),
    ]

    for (cx, cy) in corner_positions:
        corner_circle = (
            cq.Workplane("XY")
            .workplane(offset=outer_height)
            .center(cx, cy)
            .circle(corner_circle_dia / 2.0)
            .extrude(corner_circle_height)
        )
        result = result.union(corner_circle)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00852000/gpt_generated.stl")