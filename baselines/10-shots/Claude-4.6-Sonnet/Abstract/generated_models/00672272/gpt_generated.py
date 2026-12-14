
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    length = 160.0
    width = 20.0
    extrusion = 6.0

    # Small square dimensions
    sq_side = width          # same width as rectangle
    sq_length = length / 16  # 1/16 the length of the rectangle
    sq_extrusion = extrusion / 3  # 1/3 the extrusion height

    # Create the main rectangular body
    main_body = (
        cq.Workplane("XY")
        .box(length, width, extrusion, centered=True)
    )

    # The main box is centered at origin, so its short edges are at x = ±length/2
    # Each small square tab is centered on the short edge, extending outward

    # Left tab: centered at x = -(length/2 + sq_length/2), y=0
    left_tab = (
        cq.Workplane("XY")
        .box(sq_length, sq_side, sq_extrusion, centered=True)
        .translate((-(length / 2 + sq_length / 2), 0, 0))
    )

    # Right tab: centered at x = +(length/2 + sq_length/2), y=0
    right_tab = (
        cq.Workplane("XY")
        .box(sq_length, sq_side, sq_extrusion, centered=True)
        .translate((+(length / 2 + sq_length / 2), 0, 0))
    )

    # Union all parts together
    result = main_body.union(left_tab).union(right_tab)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672272/gpt_generated.stl")