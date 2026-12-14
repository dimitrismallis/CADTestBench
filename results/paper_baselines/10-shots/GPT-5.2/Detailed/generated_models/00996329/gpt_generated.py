
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    width = 0.333333
    height = 0.083333
    length = 0.666667  # given as 0.75 - height

    # Make an "L" profile in the XY plane, then extrude in +Z by `height`
    # Profile definition:
    # Outer rectangle: length x width
    # Remove inner rectangle: (length - height) x (width - height) from the top-right corner
    l_profile = (
        cq.Sketch()
        .rect(length, width)
        .rect(length - height, width - height, mode="s")  # subtract inner to form "L"
    )

    final_result = (
        cq.Workplane("XY")
        .placeSketch(l_profile)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00996329/gpt_generated.stl")