
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 20.0   # outer radius (mm)
    inner_radius = 12.0   # medium-sized inner radius (mm)
    length = 200.0        # very long cylinder (mm)

    # Create the outer cylinder
    outer = cq.Workplane("XY").cylinder(length, outer_radius)

    # Create the inner cylinder (bore) to hollow it out
    inner = cq.Workplane("XY").cylinder(length, inner_radius)

    # Subtract inner from outer to create hollow cylinder
    final_result = outer.cut(inner)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00008138/gpt_generated.stl")