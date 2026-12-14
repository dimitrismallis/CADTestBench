
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    flat_to_flat = 40.0   # mm (distance between opposite sides)
    thickness = 5.0       # mm

    # For a regular hexagon, apothem a = flat_to_flat/2, and a = R*cos(pi/6)
    # so circumradius R = a / cos(pi/6)
    a = flat_to_flat / 2.0
    R = a / math.cos(math.pi / 6.0)

    final_result = (
        cq.Workplane("XY")
        .polygon(6, 2.0 * R)   # polygon(nSides, diameter across vertices)
        .extrude(thickness)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009823/gpt_generated.stl")