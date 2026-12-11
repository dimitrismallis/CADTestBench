
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Frame dimensions
    outer_size = 100   # Outer square side length (mm)
    inner_size = 70    # Inner square side length (mm)
    thickness = 10     # Frame thickness/height (mm)

    # Create the outer square
    outer = cq.Workplane("XY").rect(outer_size, outer_size)

    # Create the frame by subtracting the inner square (cutout)
    result = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(thickness)
        .faces(">Z").workplane()
        .rect(inner_size, inner_size)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00038614/gpt_generated.stl")