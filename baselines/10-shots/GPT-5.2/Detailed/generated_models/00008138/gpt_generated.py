
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.75
    od = 0.07812
    id_ = 0.046741

    outer_r = od / 2.0
    inner_r = id_ / 2.0

    result = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
        .translate((0, 0, height / 2.0))
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00008138/gpt_generated.stl")