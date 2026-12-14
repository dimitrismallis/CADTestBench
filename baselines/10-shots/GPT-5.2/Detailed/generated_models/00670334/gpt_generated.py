
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    length = 0.75
    width = 0.4
    height = 0.2375
    hole_diam = 0.11875

    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(hole_diam)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670334/gpt_generated.stl")