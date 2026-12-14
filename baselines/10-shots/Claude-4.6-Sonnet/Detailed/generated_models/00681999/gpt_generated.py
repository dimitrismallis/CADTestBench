
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    rect_width = 0.75
    rect_height = 0.5
    depth = 0.25

    # Square cutout dimensions
    sq_size = 0.25

    # The square cutout:
    # - top edge aligns with the center of the top edge of the rectangle
    #   => top of cutout is at y = 0 (center of rectangle in Y)
    # - extends downward => bottom of cutout is at y = -sq_size = -0.25
    # - centered horizontally on the rectangle => x from -sq_size/2 to +sq_size/2

    # Rectangle is centered at origin: x in [-0.375, 0.375], y in [-0.25, 0.25]
    # Cutout top edge at y = 0 (center of top edge of rectangle means center Y = 0)
    # Cutout center in Y: 0 - sq_size/2 = -0.125
    # Cutout center in X: 0

    cutout_center_x = 0.0
    cutout_center_y = -sq_size / 2  # = -0.125

    result = (
        cq.Workplane("XY")
        .rect(rect_width, rect_height)
        .extrude(depth)
        .faces(">Z")
        .workplane()
        .center(cutout_center_x, cutout_center_y)
        .rect(sq_size, sq_size)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681999/gpt_generated.stl")