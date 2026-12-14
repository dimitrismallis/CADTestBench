
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side_length = 1.5
    height = 0.016238

    result = (
        cq.Workplane("XY")
        .polygon(6, side_length * 2, circumscribed=False)
        .extrude(height)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00009823/gpt_generated.stl")