
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    outer_size = 1.5
    outer_fillet = 0.157235
    height = 0.655147

    inner_size = 1.44759
    inner_fillet = 0.13103
    cut_depth = height  # negative extrude by full height

    # Outer solid: rounded-corner square extruded
    outer = (
        cq.Workplane("XY")
        .sketch()
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(outer_fillet)
        .finalize()
        .extrude(height)
    )

    # Inner cavity: rounded-corner square cut from the top face down through the full height
    mold = (
        outer
        .faces(">Z").workplane()
        .sketch()
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_fillet)
        .finalize()
        .cutBlind(-cut_depth)
    )

    # Center vertically by translating up by half the height (so Z spans [-h/2, +h/2])
    final_result = mold.translate((0, 0, height / 2.0))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997753/gpt_generated.stl")