
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_diameter = 1.5
    inner_diameter = 0.738636
    height = 0.113636

    result = (
        cq.Workplane("XY")
        .circle(outer_diameter / 2)
        .extrude(height)
        .faces(">Z")
        .workplane()
        .hole(inner_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670817/gpt_generated.stl")