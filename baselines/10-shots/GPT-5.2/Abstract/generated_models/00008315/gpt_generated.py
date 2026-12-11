
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Tall, very long, and very narrow rectangular prism (units: mm)
    length = 300.0   # very long (X)
    width  = 10.0    # very narrow (Y)
    height = 80.0    # tall (Z)

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00008315/gpt_generated.stl")