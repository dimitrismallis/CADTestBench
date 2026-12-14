
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    extrude_len = 0.75
    mid_length = 0.234841
    bottom_length = 0.11742
    mid_height = 0.280088  # provided; not used directly in the vertex definition
    top_height = 0.204477
    bottom_height = 0.279461
    mid_shift = 0.004644
    bottom_shift = 0.002349

    # Define the irregular pentagon vertices in XY (ordered around the perimeter)
    top_v = (0.0, top_height)
    mid_left = (-mid_length / 2.0 + mid_shift, 0.0)
    bot_left = (-bottom_length / 2.0 + bottom_shift, -bottom_height)
    bot_right = (bottom_length / 2.0 + bottom_shift, -bottom_height)
    mid_right = (mid_length / 2.0 + mid_shift, 0.0)

    pts = [top_v, mid_left, bot_left, bot_right, mid_right]

    # Create a closed wire from points and extrude to form the pentagonal prism
    prism = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_len)
    )

    final_result = prism
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998398/gpt_generated.stl")