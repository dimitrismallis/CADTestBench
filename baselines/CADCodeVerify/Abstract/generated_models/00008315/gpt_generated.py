import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions for a tall, very long, very narrow rectangular prism
    length = 100.0  # X direction (very long)
    width = 5.0     # Y direction (very narrow)
    height = 80.0   # Z direction (much taller)
    result = cq.Workplane("XY").box(length, width, height)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00008315/gpt_generated.stl')