
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.75
    width = 0.4
    height = 0.2375
    hole_diameter = 0.11875

    # Create the rectangular base and extrude it
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        # Select the top face and add a workplane for the hole
        .faces(">Z")
        .workplane()
        # Add a circular hole at the center with the specified diameter
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670334/gpt_generated.stl")