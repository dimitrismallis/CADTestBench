
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_width  = 120.0   # width of the base rectangle
    base_height = 10.0    # height of the base rectangle (width ~12x height)
    base_depth  = 3.0     # extrusion depth (thin)

    # Each hole is slightly less than half the base dimensions
    hole_w = (base_width / 2) * 0.80   # 80% of half-width  = 40% of total width
    hole_h = base_height * 0.60        # 60% of base height

    # Gap between the two holes and from the edges
    gap_x = (base_width - 2 * hole_w) / 3   # equal spacing: edge | gap | hole | gap | hole | gap | edge
    gap_y = (base_height - hole_h) / 2       # centered vertically

    # Centers of the two holes (symmetric about Y-axis)
    # Left hole center X:  -base_width/2 + gap_x + hole_w/2
    # Right hole center X: +base_width/2 - gap_x - hole_w/2
    left_cx  = -base_width / 2 + gap_x + hole_w / 2
    right_cx =  base_width / 2 - gap_x - hole_w / 2
    hole_cy  = 0.0   # centered vertically (base rectangle is centered at origin)

    # --- Build the model ---
    result = (
        cq.Workplane("XY")
        # 1. Base extruded rectangle
        .rect(base_width, base_height)
        .extrude(base_depth)

        # 2. Select top face and create workplane for holes
        .faces(">Z")
        .workplane()

        # 3. Left rectangular hole
        .center(left_cx, hole_cy)
        .rect(hole_w, hole_h)
        .cutBlind(base_depth)   # cut all the way through

        # 4. Move to right hole center and cut
        .faces(">Z")
        .workplane()
        .center(right_cx, hole_cy)
        .rect(hole_w, hole_h)
        .cutBlind(base_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00521437/gpt_generated.stl")