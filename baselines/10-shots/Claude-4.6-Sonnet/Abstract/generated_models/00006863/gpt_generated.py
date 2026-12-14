
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create an extruded rectangle (box)
    # Rectangle dimensions: 80mm x 50mm
    # Extrusion height: 20mm
    result = (
        cq.Workplane("XY")
        .rect(80, 50)   # Draw a rectangle 80mm wide x 50mm tall
        .extrude(20)    # Extrude it 20mm in the Z direction
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00006863/gpt_generated.stl")