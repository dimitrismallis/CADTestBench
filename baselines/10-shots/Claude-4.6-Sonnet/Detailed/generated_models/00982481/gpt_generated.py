
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the base cylinder
    base_cylinder = (
        cq.Workplane("XY")
        .circle(0.681818 / 2)
        .extrude(0.681818)
    )

    # Create the larger cylindrical segment near the top of the base cylinder
    top_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=0.681818)
        .circle(1.5 / 2)
        .extrude(0.252273)
    )

    # Combine both cylinders
    result = base_cylinder.union(top_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00982481/gpt_generated.stl")