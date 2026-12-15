
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    circumradius = 20  # Distance from center to vertex (mm)
    extrude_height = 10  # Height of extrusion (mm)

    # A regular octagon has 8 sides.
    # We'll build it using polygon() which takes number of sides and diameter.
    # The 'diameter' in CadQuery's polygon() is the diameter of the circumscribed circle
    # (i.e., 2 * circumradius).

    final_result = (
        cq.Workplane("XY")
        .polygon(8, circumradius * 2)  # 8-sided polygon, diameter = 2 * circumradius
        .extrude(extrude_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670441/gpt_generated.stl")