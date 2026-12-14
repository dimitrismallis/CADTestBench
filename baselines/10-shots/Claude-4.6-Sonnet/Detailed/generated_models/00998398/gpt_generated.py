
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    extrude_length = 0.75
    mid_length = 0.234841
    bottom_length = 0.11742
    mid_height = 0.280088
    top_height = 0.204477
    bottom_height = 0.279461
    mid_shift = 0.004644
    bottom_shift = 0.002349

    # Define the 5 vertices of the irregular pentagon
    top_vertex        = (0,                                  top_height)
    mid_left_vertex   = (-mid_length / 2 + mid_shift,        0)
    bot_left_vertex   = (-bottom_length / 2 + bottom_shift, -bottom_height)
    bot_right_vertex  = ( bottom_length / 2 + bottom_shift, -bottom_height)
    mid_right_vertex  = ( mid_length / 2 + mid_shift,        0)

    # Build the pentagon as a closed polyline and extrude
    pts = [
        top_vertex,
        mid_left_vertex,
        bot_left_vertex,
        bot_right_vertex,
        mid_right_vertex,
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998398/gpt_generated.stl")