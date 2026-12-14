
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base = 60.0      # base length of the right triangle (along X)
    height = 40.0    # height of the right triangle (along Y)
    thickness = 5.0  # extrusion thickness (marginal)

    # --- Draw the right triangle profile on the XY plane ---
    # Vertices:
    #   (0, 0)        — right-angle corner
    #   (base, 0)     — bottom-right corner
    #   (0, height)   — top-left corner

    triangle = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base, 0)
        .lineTo(0, height)
        .close()
        .extrude(thickness)
    )

    return triangle

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00675092/gpt_generated.stl")