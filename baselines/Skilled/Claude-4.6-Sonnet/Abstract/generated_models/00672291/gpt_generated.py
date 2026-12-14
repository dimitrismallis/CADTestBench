
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    total_height = 80.0   # total height of the vertical leg
    total_width  = 60.0   # total width of the horizontal leg
    thickness    = 8.0    # thickness of both legs
    depth        = 40.0   # extrusion depth (length of the bracket)

    # --- Draw the L-shaped profile on the XY plane ---
    # Starting at the bottom-left corner and tracing the L outline clockwise:
    #
    #  (0, total_height)
    #       |
    #       |  thickness
    #       |
    #  (0,0) -------- (total_width, 0)
    #                        |
    #                   (total_width, thickness)
    #                        |
    #              (thickness, thickness)
    #                        |
    #              (thickness, total_height)
    #
    profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(total_width, 0)
        .lineTo(total_width, thickness)
        .lineTo(thickness, thickness)
        .lineTo(thickness, total_height)
        .lineTo(0, total_height)
        .close()
    )

    # --- Extrude the L profile along the Z axis ---
    bracket = profile.extrude(depth)

    return bracket

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672291/gpt_generated.stl")