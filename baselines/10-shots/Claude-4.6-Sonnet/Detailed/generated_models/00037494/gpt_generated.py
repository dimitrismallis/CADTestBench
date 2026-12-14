
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_size = 0.23077
    inner_size = 0.18462  # 0.23077 - 2 * 0.023077
    length = 0.75

    # Create outer box using XZ plane (extrude along Y)
    outer = (
        cq.Workplane("XZ")
        .rect(outer_size, outer_size)
        .extrude(length)
    )

    # Create inner box (hole) using XZ plane
    inner = (
        cq.Workplane("XZ")
        .rect(inner_size, inner_size)
        .extrude(length)
    )

    # Subtract inner from outer to create hollow pipe
    result = outer.cut(inner)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00037494/gpt_generated.stl")