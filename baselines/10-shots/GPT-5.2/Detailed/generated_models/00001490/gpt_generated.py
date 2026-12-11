
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.48649
    radius = 0.75
    cut_diameter = 0.243243243243244

    final_result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(cut_diameter)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00001490/gpt_generated.stl")