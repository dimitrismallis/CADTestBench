
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_width  = 40.0   # outer width (X)
    outer_depth  = 30.0   # outer depth (Y)
    height       = 60.0   # pipe height (Z)
    wall_thickness = 4.0  # wall thickness

    inner_width  = outer_width - 2 * wall_thickness
    inner_depth  = outer_depth - 2 * wall_thickness

    # --- Build the pipe ---
    # Create outer rectangle, extrude, then subtract inner rectangle
    pipe = (
        cq.Workplane("XY")
        .rect(outer_width, outer_depth)
        .extrude(height)
        .faces(">Z")
        .workplane()
        .rect(inner_width, inner_depth)
        .cutThruAll()
    )

    return pipe

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670256/gpt_generated.stl")