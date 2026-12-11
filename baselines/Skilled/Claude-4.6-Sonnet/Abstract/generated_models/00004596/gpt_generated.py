
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 10.0   # Outer radius of the cylinder
    inner_radius = 2.0    # Small inner radius (hollow core)
    height = 100.0        # Long cylinder height

    # Create the outer cylinder
    outer = cq.Workplane("XY").cylinder(height, outer_radius)

    # Create the inner cylinder (to be subtracted)
    inner = cq.Workplane("XY").cylinder(height, inner_radius)

    # Subtract inner from outer to create hollow cylinder
    final_result = outer.cut(inner)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00004596/gpt_generated.stl")