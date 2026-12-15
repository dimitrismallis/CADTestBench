
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.75
    od = 0.85714
    id_ = 0.535714

    final_result = (
        cq.Workplane("XY")
        .circle(od / 2.0)
        .circle(id_ / 2.0)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00004495/gpt_generated.stl")