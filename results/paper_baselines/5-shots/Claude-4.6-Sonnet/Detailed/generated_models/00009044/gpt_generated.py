
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 1.5 / 2
    cutout_radius = 0.237219 / 2
    height = 0.375

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
        .faces(">Z").workplane()
        .circle(cutout_radius)
        .cutThruAll()
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00009044/gpt_generated.stl")