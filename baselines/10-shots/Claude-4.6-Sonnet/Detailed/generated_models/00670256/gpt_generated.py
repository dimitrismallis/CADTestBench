
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.1875
    width = 0.1875
    height = 0.75
    padding = 0.014063

    # Create the outer rectangle and inner rectangle (hollow pipe)
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .rect(length - 2 * padding, width - 2 * padding)
        .extrude(height)
    )

    # Rotate 90 degrees around the x-axis
    result = result.rotate((0, 0, 0), (1, 0, 0), 90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670256/gpt_generated.stl")