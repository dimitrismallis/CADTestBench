
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_side = 1.5
    height = 0.023438
    margin_each_side = 0.05625  # reduction on each side

    top_side = base_side - 2.0 * margin_each_side

    base = cq.Workplane("XY").rect(base_side, base_side).extrude(height)

    top = (
        cq.Workplane("XY")
        .workplane(offset=height)  # place on top of the base
        .rect(top_side, top_side)
        .extrude(height)
    )

    final_result = base.union(top)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00676218/gpt_generated.stl")