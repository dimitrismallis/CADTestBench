
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.375
    outer_diam = 1.5
    cutout_diam = 0.237219

    final_result = (
        cq.Workplane("XY")
        .circle(outer_diam / 2.0)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(cutout_diam)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009044/gpt_generated.stl")