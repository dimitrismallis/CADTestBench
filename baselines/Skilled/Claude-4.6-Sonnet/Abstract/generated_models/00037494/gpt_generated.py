
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_size = 40.0       # outer square side length
    inner_size = 30.0       # inner square side length (creates wall thickness of 5mm)
    pipe_length = 100.0     # length of the pipe along Y-axis

    # --- Create the outer square profile on the XZ plane and extrude along Y ---
    outer = (
        cq.Workplane("XZ")
        .rect(outer_size, outer_size)
        .extrude(pipe_length)
    )

    # --- Create the inner square profile on the XZ plane and cut through ---
    inner = (
        cq.Workplane("XZ")
        .rect(inner_size, inner_size)
        .extrude(pipe_length)
    )

    # --- Subtract the inner solid from the outer solid ---
    final_result = outer.cut(inner)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00037494/gpt_generated.stl")