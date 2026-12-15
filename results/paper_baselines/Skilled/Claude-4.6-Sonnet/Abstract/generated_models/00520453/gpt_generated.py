
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_width = 20.0      # width of the base of the isosceles triangle
    length     = 80.0      # length (height) of the triangle (the "long" dimension)
    thickness  = 10.0      # extrusion thickness

    # --- Define the isosceles triangle vertices ---
    # Base centered at origin, apex pointing in +Y direction
    half_base = base_width / 2.0
    p1 = (-half_base, 0.0)   # bottom-left
    p2 = ( half_base, 0.0)   # bottom-right
    p3 = (       0.0, length) # apex

    # --- Build and extrude ---
    final_result = (
        cq.Workplane("XY")
        .moveTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520453/gpt_generated.stl")