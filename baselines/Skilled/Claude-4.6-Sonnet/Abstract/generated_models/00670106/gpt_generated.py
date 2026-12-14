
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Short cylinder with a very large diameter
    # Large diameter: 200mm, Short height: 20mm
    diameter = 200.0
    height = 20.0
    radius = diameter / 2.0

    final_result = cq.Workplane("XY").cylinder(height, radius)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670106/gpt_generated.stl")