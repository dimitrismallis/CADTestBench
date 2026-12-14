
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    square_size = 50.0       # side length of the main square
    extrude_height = 20.0    # extrusion height of the main square (upward +Z)

    tab_width = square_size / 5.0   # width of the side rectangles (~1/5 of square)
    tab_length = square_size        # same length as the square side
    tab_height = extrude_height     # same extrusion extent

    # --- Main square extruded upward along +Z ---
    main_body = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(extrude_height)
    )

    # --- Left tab: attached to the left side of the square ---
    # The main square spans from -square_size/2 to +square_size/2 in X.
    # The left tab is centered at x = -(square_size/2 + tab_width/2), y = 0
    left_tab_x = -(square_size / 2.0 + tab_width / 2.0)

    left_tab = (
        cq.Workplane("XY")
        .center(left_tab_x, 0)
        .rect(tab_width, tab_length)
        .extrude(-tab_height)   # extrude in -Z (opposite direction)
    )

    # --- Right tab: attached to the right side of the square ---
    right_tab_x = (square_size / 2.0 + tab_width / 2.0)

    right_tab = (
        cq.Workplane("XY")
        .center(right_tab_x, 0)
        .rect(tab_width, tab_length)
        .extrude(-tab_height)   # extrude in -Z (opposite direction)
    )

    # --- Combine all parts ---
    final_result = main_body.union(left_tab).union(right_tab)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520130/gpt_generated.stl")