
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    side = 1.5
    height = 0.1125
    hole_d = 0.15

    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(hole_d)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672804/gpt_generated.stl")