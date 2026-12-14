
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a square base extruded to the specified height
    result = (
        cq.Workplane("XY")
        .rect(1.5, 1.5)
        .extrude(0.1125)
        .faces(">Z").workplane()
        .hole(0.15)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672804/gpt_generated.stl")