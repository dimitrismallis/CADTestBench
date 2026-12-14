
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the rectangular box
    box = (
        cq.Workplane("XY")
        .box(0.9, 1.5, 0.75)
    )

    # Add a circular hole with diameter 0.45 units
    # Offset 0.075 units to the left (negative X direction) from center
    result = (
        box
        .faces(">Z").workplane()
        .center(-0.075, 0)
        .hole(0.45)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670231/gpt_generated.stl")