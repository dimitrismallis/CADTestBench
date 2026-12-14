
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    hex_flat_to_flat = 40.0   # across flats (mm)
    hex_height = 20.0         # extrusion height (mm)

    cyl_clearance = 2.0       # make cylinder slightly smaller than hex (mm)
    cyl_height = hex_height / 2.0

    # For a regular hexagon: across_flats = sqrt(3) * R (R = circumradius)
    hex_R = hex_flat_to_flat / math.sqrt(3.0)
    cyl_radius = max(0.1, hex_R - cyl_clearance)

    # --- Model ---
    hex_prism = cq.Workplane("XY").polygon(6, 2.0 * hex_R).extrude(hex_height)

    final_result = (
        hex_prism
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00980651/gpt_generated.stl")