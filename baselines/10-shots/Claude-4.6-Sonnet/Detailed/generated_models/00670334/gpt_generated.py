
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.75
    width = 0.4
    height = 0.2375
    hole_diameter = 0.11875

    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670334/gpt_generated.stl")