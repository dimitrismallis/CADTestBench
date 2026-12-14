
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    n_sides = 8
    across_flats = 40.0   # mm (distance between opposite sides)
    height = 10.0         # mm extrusion height

    # CadQuery's polygon() takes a circumscribed circle diameter.
    # Convert across-flats (2*apothem) to circumdiameter (2*R):
    # apothem a = R*cos(pi/n)  =>  2a = 2R*cos(pi/n)  =>  D = (2a)/cos(pi/n)
    circum_diameter = across_flats / math.cos(math.pi / n_sides)

    final_result = (
        cq.Workplane("XY")
        .polygon(n_sides, circum_diameter)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670441/gpt_generated.stl")