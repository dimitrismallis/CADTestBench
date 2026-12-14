
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_size = 0.23077
    wall_thickness = 0.023077
    inner_size = outer_size - 2 * wall_thickness  # 0.18462
    length = 0.75

    # Create the outer rectangular pipe body
    # Sketch on XZ plane, extrude along Y-axis
    outer = (
        cq.Workplane("XZ")
        .rect(outer_size, outer_size)
        .extrude(length)
    )

    # Create the inner cutout (hollow core)
    inner = (
        cq.Workplane("XZ")
        .rect(inner_size, inner_size)
        .extrude(length)
    )

    # Subtract inner from outer to create the hollow pipe
    final_result = outer.cut(inner)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00037494/gpt_generated.stl")