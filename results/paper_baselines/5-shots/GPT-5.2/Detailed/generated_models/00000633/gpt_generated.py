
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    length = 0.75
    width = 0.1875
    height = 0.00391
    hole_dia = 0.12512

    final_result = (
        cq.Workplane("XY")
        .box(length, width, height)
        .faces(">Z").workplane()
        .hole(hole_dia)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00000633/gpt_generated.stl")