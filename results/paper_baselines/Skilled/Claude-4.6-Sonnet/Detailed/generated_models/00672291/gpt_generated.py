
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Dimensions ---
    main_length = 0.75   # length of the main body (along X)
    main_width  = 0.015  # width (thickness) of the main body (along Y)
    main_height = 0.3    # height of the main body (along Z)

    top_ext_width  = 0.15   # width of the top extension (along Y)
    top_ext_height = main_width  # height of the top extension = main body width = 0.015

    # --- Draw the L-shaped profile on the XZ plane, then extrude along Y ---
    # The L-shape consists of:
    #   1. Vertical leg: main_length (X) x main_height (Z)
    #   2. Top extension: top_ext_width (X) x top_ext_height (Z) sitting on top of the left end
    #
    # We'll draw the profile in 2D (X horizontal, Z vertical) and extrude by main_width.
    #
    # Corner coordinates of the L-shape (starting from bottom-left, going clockwise):
    #
    #   (0, main_height)  ----  (top_ext_width, main_height)
    #          |                        |
    #   (0, main_height - top_ext_height) -- (top_ext_width, main_height - top_ext_height)
    #          |                                                    |
    #   (0, 0) ----------------------------------------- (main_length, 0)
    #                                                              |
    #                                              (main_length, main_width)  [bottom right top]
    #
    # Full L-shape vertices (counter-clockwise from bottom-left):

    pts = [
        (0,              0),                              # bottom-left
        (main_length,    0),                              # bottom-right
        (main_length,    main_width),                     # bottom-right top edge (thin base)
        (top_ext_width,  main_width),                     # inner corner bottom
        (top_ext_width,  main_height),                    # top of extension right side
        (0,              main_height),                    # top-left
    ]

    # Build the L-shaped profile on the XZ plane and extrude along Y (main_width)
    profile = (
        cq.Workplane("XZ")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(pts[5][0], pts[5][1])
        .close()
        .extrude(main_width)
    )

    final_result = profile
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672291/gpt_generated.stl")