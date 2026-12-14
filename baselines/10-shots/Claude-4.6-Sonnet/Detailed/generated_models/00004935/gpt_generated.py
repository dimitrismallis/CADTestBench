
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base cylinder: diameter 1.5, height 0.114796
    base_radius = 1.5 / 2
    base_height = 0.114796

    base_cylinder = (
        cq.Workplane("XY")
        .circle(base_radius)
        .extrude(base_height)
    )

    # Top cylinder: diameter 1.17857, height 0.306123
    top_radius = 1.17857 / 2
    top_height = 0.306123

    top_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .circle(top_radius)
        .extrude(top_height)
    )

    # Combine both cylinders
    result = base_cylinder.union(top_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00004935/gpt_generated.stl")