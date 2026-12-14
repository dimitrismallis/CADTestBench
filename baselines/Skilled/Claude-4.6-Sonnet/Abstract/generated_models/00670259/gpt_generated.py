
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_width  = 40.0   # outer width (X)
    outer_height = 30.0   # outer height (Y)
    wall_thickness = 3.0  # wall thickness
    pipe_length  = 200.0  # length along Z

    inner_width  = outer_width  - 2 * wall_thickness
    inner_height = outer_height - 2 * wall_thickness

    # --- Build the pipe ---
    # Create outer rectangle profile, then subtract inner rectangle, then extrude
    pipe = (
        cq.Workplane("XY")
        .rect(outer_width, outer_height)          # outer profile
        .workplane()
        .rect(inner_width, inner_height)          # inner profile (hole)
        .extrude(pipe_length, combine=False)
    )

    # Use the correct approach: extrude outer, then cut inner channel
    outer = (
        cq.Workplane("XY")
        .rect(outer_width, outer_height)
        .extrude(pipe_length)
    )

    inner = (
        cq.Workplane("XY")
        .rect(inner_width, inner_height)
        .extrude(pipe_length)
    )

    final_result = outer.cut(inner)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670259/gpt_generated.stl")