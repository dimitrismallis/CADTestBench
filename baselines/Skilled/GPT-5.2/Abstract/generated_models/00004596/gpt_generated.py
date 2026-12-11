
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    outer_radius = 20.0   # mm
    inner_radius = 3.0    # mm (small inner radius)
    height = 200.0        # mm (long)

    # Create a hollow cylinder by extruding an annulus
    final_result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00004596/gpt_generated.stl")