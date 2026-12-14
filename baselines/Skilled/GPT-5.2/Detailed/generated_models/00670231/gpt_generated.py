
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.9
    width  = 1.5
    height = 0.75

    hole_d = 0.45
    hole_offset_left = 0.075  # from center towards the left (-X)

    # --- Base solid: rectangular prism extruded in +Z from XY plane ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Hole: on top face, offset slightly to the left, cut through all ---
    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(-hole_offset_left, 0)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670231/gpt_generated.stl")