
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_diameter = 1.5
    base_height = 0.114796

    top_diameter = 1.17857
    top_height = 0.306123

    # Create the base (larger) cylinder
    base_cylinder = (
        cq.Workplane("XY")
        .circle(base_diameter / 2)
        .extrude(base_height)
    )

    # Create the top (smaller) cylinder, positioned on top of the base
    top_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .circle(top_diameter / 2)
        .extrude(top_height)
    )

    # Combine both cylinders into a single compound/union
    final_result = base_cylinder.union(top_cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00004935/gpt_generated.stl")