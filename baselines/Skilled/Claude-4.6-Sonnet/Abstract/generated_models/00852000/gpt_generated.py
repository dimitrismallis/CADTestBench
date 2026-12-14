
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    sq_length = 40.0
    sq_width  = 40.0
    sq_height = 6.0
    wall_thickness = 2.0

    center_circle_radius = 5.0
    center_circle_height = 4.0  # slightly less than sq_height

    corner_circle_radius = 3.5   # slightly smaller than center circle
    corner_circle_height = 4.5   # slightly less than sq_height
    corner_offset = 13.0         # distance from center to each corner circle

    # --- Base square (box), centered at origin ---
    result = cq.Workplane("XY").box(sq_length, sq_width, sq_height, centered=(True, True, False))

    # --- Hollow out the inside (open bottom, keep top) ---
    # Shell with negative thickness to hollow inward, then cut the bottom face open
    inner_length = sq_length - 2 * wall_thickness
    inner_width  = sq_width  - 2 * wall_thickness

    # Cut a rectangular pocket from the bottom, leaving the top face intact
    result = (
        result
        .faces("<Z").workplane()
        .rect(inner_length, inner_width)
        .cutBlind(-(sq_height - wall_thickness))  # leave wall_thickness at top
    )

    # --- Center circle extruded from the bottom of the square ---
    result = (
        result
        .faces("<Z").workplane()
        .circle(center_circle_radius)
        .extrude(center_circle_height)
    )

    # --- Four corner circles on top of the square ---
    offsets = [
        ( corner_offset,  corner_offset),
        (-corner_offset,  corner_offset),
        (-corner_offset, -corner_offset),
        ( corner_offset, -corner_offset),
    ]

    for (cx, cy) in offsets:
        result = (
            result
            .faces(">Z").workplane()
            .center(cx, cy)
            .circle(corner_circle_radius)
            .extrude(corner_circle_height)
        )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00852000/gpt_generated.stl")