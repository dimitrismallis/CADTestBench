
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the base rectangular block: 0.75 (X) x 0.5 (Y) x 0.75 (Z)
    base = (
        cq.Workplane("XY")
        .box(0.75, 0.5, 0.75, centered=True)
    )
    
    # The cutout rectangle is 0.25 (X) x 0.5 (Y), positioned in the middle horizontally
    # and aligned with the top edge, extruded downward by 0.25 units
    # Top face is at Z = 0.75/2 = 0.375
    # The cutout goes from Z = 0.375 down to Z = 0.375 - 0.25 = 0.125
    
    result = (
        base
        .faces(">Z").workplane()
        # The cutout is centered in X (middle of the rectangle)
        # and spans the full Y width (0.5), so we cut through Y fully
        .rect(0.25, 0.5)
        .cutBlind(0.25)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00682073/gpt_generated.stl")