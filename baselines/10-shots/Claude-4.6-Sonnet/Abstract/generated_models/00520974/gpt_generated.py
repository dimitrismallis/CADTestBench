
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    side_length = 20.0
    extrusion_length = 2 * side_length  # Twice the side length = 40mm

    result = (
        cq.Workplane("XY")
        .rect(side_length, side_length)
        .extrude(extrusion_length)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520974/gpt_generated.stl")