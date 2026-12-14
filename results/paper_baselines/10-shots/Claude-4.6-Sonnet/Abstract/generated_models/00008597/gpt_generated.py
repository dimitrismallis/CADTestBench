
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a 50mm x 50mm square and extrude it 20mm
    result = (
        cq.Workplane("XY")
        .rect(50, 50)
        .extrude(20)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00008597/gpt_generated.stl")