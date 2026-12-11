
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.09494
    od = 1.5
    hole_d = 0.93038

    final_result = (
        cq.Workplane("XY")
        .circle(od / 2.0)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(hole_d)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00003801/gpt_generated.stl")