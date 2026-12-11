
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    hex_diameter = 30.0   # diameter (flat-to-flat, i.e. "across flats")
    height = 10.0         # extrusion height

    # --- Create Hexagon ---
    # polygon(nSides, diameter) — diameter is the circumscribed circle (vertex-to-vertex)
    # To get a flat-to-flat distance of hex_diameter, convert:
    # circumscribed_diameter = hex_diameter / cos(30°)
    circumscribed_diameter = hex_diameter / math.cos(math.radians(30))

    final_result = (
        cq.Workplane("XY")
        .polygon(6, circumscribed_diameter)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009823/gpt_generated.stl")