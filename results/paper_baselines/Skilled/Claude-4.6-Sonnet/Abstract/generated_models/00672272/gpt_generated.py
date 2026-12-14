
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 160.0
    width = 20.0
    height = 4.0  # small extrusion amount

    # Small square dimensions
    sq_size = width          # same width as rectangle
    sq_length = length / 16  # 1/16 of the rectangle length
    sq_height = height / 3   # 1/3 of the extrusion height

    # --- Main rectangular body ---
    main_body = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Small square tabs on each short end ---
    # The rectangle is centered at origin, so short edges are at x = ±length/2
    # Each tab connects to the center of the short edge

    # Left tab: centered at x = -(length/2 + sq_length/2), y = 0
    left_tab = (
        cq.Workplane("XY")
        .center(-(length / 2 + sq_length / 2), 0)
        .rect(sq_length, sq_size)
        .extrude(sq_height)
    )

    # Right tab: centered at x = +(length/2 + sq_length/2), y = 0
    right_tab = (
        cq.Workplane("XY")
        .center((length / 2 + sq_length / 2), 0)
        .rect(sq_length, sq_size)
        .extrude(sq_height)
    )

    # --- Combine all parts ---
    final_result = (
        main_body
        .union(left_tab)
        .union(right_tab)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672272/gpt_generated.stl")