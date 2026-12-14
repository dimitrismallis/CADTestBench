
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 20.0   # Outer radius in mm
    inner_radius = 15.0   # Inner radius in mm
    height = 40.0         # Height in mm

    # Create the outer cylinder
    outer = cq.Workplane("XY").cylinder(height, outer_radius)

    # Subtract the inner cylinder to create the hollow
    inner = cq.Workplane("XY").cylinder(height, inner_radius)

    final_result = outer.cut(inner)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00004495/gpt_generated.stl")