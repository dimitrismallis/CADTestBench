
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Overall L-shape dimensions
    total_height = 80.0   # total vertical height of the L
    total_width  = 60.0   # total horizontal width of the L
    thickness    = 15.0   # thickness of both arms of the L
    depth        = 20.0   # extrusion depth (into the page / +Z)

    # --- Build the L-shaped profile on the XY plane ---
    # We draw the L as a closed wire using lineTo / close()
    # Starting at the bottom-left corner, going clockwise:
    #
    #  (0, total_height) ┐
    #  │                 │ ← vertical arm (thickness wide)
    #  │  (thickness, thickness)
    #  └──────────────────┘ (total_width, 0)
    #
    l_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)                          # bottom-left
        .lineTo(total_width, 0)                # bottom-right
        .lineTo(total_width, thickness)        # up by thickness (end of horizontal arm)
        .lineTo(thickness, thickness)          # left to inner corner
        .lineTo(thickness, total_height)       # up to top of vertical arm
        .lineTo(0, total_height)               # left to top-left
        .close()                               # back to bottom-left
    )

    # --- Extrude the profile ---
    final_result = l_profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520150/gpt_generated.stl")