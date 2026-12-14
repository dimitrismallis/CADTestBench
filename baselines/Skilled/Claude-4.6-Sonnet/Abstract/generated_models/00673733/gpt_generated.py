
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 30.0   # Radius of the outer circle
    inner_radius = 22.0   # Radius of the inner circle (creates the cutout)
    offset = 12.0         # Horizontal offset of the inner circle to create crescent shape
    extrude_depth = 8.0   # Depth of extrusion

    # Create the crescent using boolean subtraction of two circles
    # Outer circle (the main body)
    outer_circle = cq.Workplane("XY").circle(outer_radius)

    # Inner circle offset to create the crescent cutout
    inner_circle = cq.Workplane("XY").center(offset, 0).circle(inner_radius)

    # Extrude both shapes
    outer_solid = outer_circle.extrude(extrude_depth)
    inner_solid = inner_circle.extrude(extrude_depth)

    # Subtract inner from outer to get crescent shape
    crescent = outer_solid.cut(inner_solid)

    return crescent

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00673733/gpt_generated.stl")