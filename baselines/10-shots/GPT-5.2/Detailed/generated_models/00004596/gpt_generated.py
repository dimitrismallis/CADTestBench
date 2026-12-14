
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 1.5
    od = 0.75
    id_hole = 0.3125

    outer_r = od / 2.0
    inner_r = id_hole / 2.0

    # Build along +Z, then rotate so the cylinder axis is horizontal (along +X)
    final_result = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
        .rotate((0, 0, 0), (0, 1, 0), 90)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00004596/gpt_generated.stl")