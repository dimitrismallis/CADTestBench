
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    h = 0.26068
    od = 1.5
    reduction_each_side = 0.013033  # reduced from both sides of OD
    id_dia = od - 2.0 * reduction_each_side

    ro = od / 2.0
    ri = id_dia / 2.0

    # Create ring on the XZ plane so its "height" is along +Y after extrude
    final_result = (
        cq.Workplane("XZ")
        .circle(ro)
        .circle(ri)
        .extrude(h)  # extrudes normal to XZ plane => along Y axis
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670279/gpt_generated.stl")