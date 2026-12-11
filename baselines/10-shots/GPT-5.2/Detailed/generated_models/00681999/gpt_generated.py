
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle dimensions (in arbitrary units)
    width = 0.75
    height = 0.5

    # Square cutout dimensions and placement
    cut_size = 0.25  # 0.25 x 0.25
    # Place the square so its top edge is at the rectangle's top edge center,
    # and it extends downward toward the rectangle center.
    # Rectangle spans y in [-height/2, +height/2], so top edge is y=+height/2.
    # Square center y should be: top_edge - cut_size/2
    cut_center_y = (height / 2.0) - (cut_size / 2.0)

    # Extrusion depth
    depth = 0.25

    # Create 2D profile with a notch, then extrude
    profile = (
        cq.Workplane("XY")
        .rect(width, height)
        .cut(
            cq.Workplane("XY")
            .center(0, cut_center_y)
            .rect(cut_size, cut_size)
        )
    )

    final_result = profile.extrude(depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681999/gpt_generated.stl")