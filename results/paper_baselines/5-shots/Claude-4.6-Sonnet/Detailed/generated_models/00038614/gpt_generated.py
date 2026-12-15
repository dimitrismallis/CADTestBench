
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_length = 1.5
    outer_width = 1.5
    padding = 0.17649
    height = 0.00265

    inner_length = outer_length - 2 * padding
    inner_width = outer_width - 2 * padding

    result = (
        cq.Workplane("XY")
        .rect(outer_length, outer_width)
        .rect(inner_length, inner_width)
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00038614/gpt_generated.stl")