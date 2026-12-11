
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    flat_to_flat = 40.0   # mm (distance between opposite sides)
    thickness = 5.0       # mm extrusion height

    # For a regular hexagon: flat-to-flat = 2 * apothem, and apothem = R * cos(pi/6)
    # => R (circumradius) = (flat_to_flat/2) / cos(pi/6)
    R = (flat_to_flat / 2.0) / math.cos(math.pi / 6.0)

    final_result = (
        cq.Workplane("XY")
        .polygon(6, 2 * R)   # polygon(nSides, diameter) where diameter = 2*circumradius
        .extrude(thickness)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00009823/gpt_generated.stl")