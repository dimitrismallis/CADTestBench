
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a large rectangle and marginally extrude it
    result = (
        cq.Workplane("XY")
        .rect(200, 150)   # Large rectangle: 200mm x 150mm
        .extrude(2)        # Marginal extrusion of 2mm
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00006013/gpt_generated.stl")