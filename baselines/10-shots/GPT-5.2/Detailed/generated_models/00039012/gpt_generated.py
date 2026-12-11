
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units: inches
    inner_d = 0.70248
    pipe_h = 0.75

    flange_od = 0.825
    flange_thk = 0.01125

    # Build as two extrusions (union): main pipe + thin flange at base
    pipe = (
        cq.Workplane("XY")
        .circle(inner_d / 2.0)
        .extrude(pipe_h)
    )

    flange = (
        cq.Workplane("XY")
        .circle(flange_od / 2.0)
        .extrude(flange_thk)
    )

    final_result = pipe.union(flange)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00039012/gpt_generated.stl")