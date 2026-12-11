
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_width  = 60.0   # total outer width of the U
    outer_height = 80.0   # total outer height of the U
    wall_thickness = 12.0 # thickness of the U walls and base
    extrude_depth  = 10.0 # how far to extrude the profile

    # Derived inner dimensions
    inner_width  = outer_width  - 2 * wall_thickness
    inner_height = outer_height - wall_thickness   # open at the top

    # Build the U-profile as a closed wire on the XY plane.
    # We trace the outline clockwise starting from the bottom-left corner.
    #
    #   (0, outer_height) _____________________ (outer_width, outer_height)
    #                     |                   |
    #                     |  (open top)       |
    #  (wall, inner_h) ---+                   +--- (outer_w-wall, inner_h)
    #                     |                   |
    #                     |  (inner cavity)   |
    #  (wall, wall)  -----+                   +----- (outer_w-wall, wall)
    #                     |___________________|
    #   (0, 0)                                       (outer_width, 0)

    wt = wall_thickness
    ow = outer_width
    oh = outer_height
    iw = inner_width
    ih = inner_height   # = oh - wt  (top of inner cavity)

    u_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(ow, 0)          # bottom edge →
        .lineTo(ow, oh)         # right outer wall ↑
        .lineTo(ow - wt, oh)    # top-right step ←
        .lineTo(ow - wt, wt)    # right inner wall ↓
        .lineTo(wt, wt)         # inner bottom ←
        .lineTo(wt, oh)         # left inner wall ↑
        .lineTo(0, oh)          # top-left step ←
        .close()                # back to (0, 0)
        .extrude(extrude_depth)
    )

    # Centre the result at the world origin
    final_result = u_profile.translate((-ow / 2, -oh / 2, -extrude_depth / 2))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672098/gpt_generated.stl")