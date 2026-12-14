
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    length = 1.5
    width = 0.83721
    height = 0.07849

    # Centered in X and Y on the origin, with the base on the XY plane (Z=0)
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009863/gpt_generated.stl")