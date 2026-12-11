
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a square with each side measuring 0.25 units
    # and extrude it to a length of 0.5 units
    final_result = (
        cq.Workplane("XY")
        .rect(0.25, 0.25)   # Square with side length 0.25 units
        .extrude(0.5)        # Extrude to a length of 0.5 units
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520974/gpt_generated.stl")