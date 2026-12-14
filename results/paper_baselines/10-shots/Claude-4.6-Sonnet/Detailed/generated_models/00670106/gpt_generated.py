
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    radius = 1.5 / 2
    height = 0.440903

    result = (
        cq.Workplane("YZ")
        .circle(radius)
        .extrude(height)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670106/gpt_generated.stl")