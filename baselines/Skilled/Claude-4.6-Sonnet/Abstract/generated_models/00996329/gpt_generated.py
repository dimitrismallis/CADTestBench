
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    total_width   = 40.0   # total width of the L (horizontal leg)
    total_height  = 60.0   # total height of the L (vertical leg)
    thickness     = 8.0    # wall thickness of both legs
    depth         = 10.0   # extrusion depth (into the page)

    # --- Build the L-shaped profile on the XY plane ---
    # Trace the outline of the "L" counter-clockwise starting at the origin (bottom-left)
    result = (
        cq.Workplane("XY")
        .moveTo(0, 0)                          # bottom-left corner
        .lineTo(total_width, 0)                # bottom-right corner
        .lineTo(total_width, thickness)        # up by wall thickness
        .lineTo(thickness, thickness)          # across to the inner corner
        .lineTo(thickness, total_height)       # up to the top of the vertical leg
        .lineTo(0, total_height)               # left to the top-left corner
        .close()                               # back to origin
        .extrude(depth)                        # extrude along +Z
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00996329/gpt_generated.stl")