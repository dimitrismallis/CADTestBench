
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units: mm by default in CadQuery, but treated as "units" per prompt)
    height = 1.23718
    radius = 0.27226

    # Create a cylinder centered on the XY plane, extruding along +Z
    final_result = cq.Workplane("XY").cylinder(height, radius)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00003219/gpt_generated.stl")