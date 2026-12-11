import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Rectangle parameters
    rect_w = 0.75
    rect_h = 0.5
    depth = 0.25

    # Square cutout parameters
    cutout_w = 0.25
    cutout_h = rect_h / 2  # Extends from top edge to halfway down

    # The top edge of the rectangle is at y = +rect_h/2
    # The cutout's top edge aligns with this, so its center is at y = +rect_h/2 - cutout_w/2
    cutout_center_y = (rect_h / 2) - (cutout_w / 2)

    # Create the main rectangle
    result = cq.Workplane("XY").box(rect_w, rect_h, depth)

    # Cut the square cutout as a through cut from the top edge, extending downward from the center of the top edge
    result = (
        result.faces(">Y")
        .workplane(centerOption="CenterOfMass")
        .center(0, -(rect_h/2 - cutout_w/2))
        .rect(cutout_w, cutout_w)
        .cutBlind(-cutout_h)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681999/gpt_generated.stl')