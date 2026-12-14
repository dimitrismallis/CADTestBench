
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define parameters
    length = 0.02812
    width = 0.02812
    extrusion_height = 0.75

    # Create a square profile on the XY plane and extrude it
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(extrusion_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00008835/gpt_generated.stl")