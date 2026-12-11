
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    outer_size = 1.5
    outer_fillet = 0.157235
    height = 0.655147

    inner_size = 1.44759
    inner_fillet = 0.13103
    cut_depth = height

    # --- Build outer body: rounded square extruded up from XY plane ---
    outer = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(outer_fillet)
        .extrude(height)
    )

    # --- Cut inner cavity from the top face down through the full height ---
    mold = (
        outer
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_fillet)
        .cutBlind(-cut_depth)
    )

    # --- Center the final object vertically (move so mid-height is at Z=0) ---
    final_result = mold.translate((0, 0, -height / 2.0))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997753/gpt_generated.stl")