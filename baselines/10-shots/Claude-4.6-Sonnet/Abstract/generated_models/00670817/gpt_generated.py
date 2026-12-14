
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 20.0
    inner_radius = outer_radius / 2
    height = 5.0

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(inner_radius * 2)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670817/gpt_generated.stl")