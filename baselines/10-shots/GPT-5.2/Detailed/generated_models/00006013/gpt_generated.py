
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    length = 0.42
    width = 0.75
    height = 0.015

    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00006013/gpt_generated.stl")