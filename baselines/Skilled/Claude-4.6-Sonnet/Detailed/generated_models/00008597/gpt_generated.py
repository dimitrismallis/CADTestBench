
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a square with length=1.5 and width=1.5, extruded to height=0.75
    final_result = (
        cq.Workplane("XY")
        .rect(1.5, 1.5)       # Draw a 1.5 x 1.5 square on the XY plane
        .extrude(0.75)         # Extrude it to a height of 0.75 units
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00008597/gpt_generated.stl")