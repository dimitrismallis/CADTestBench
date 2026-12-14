
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangle dimensions
    base_length = 1.5
    base_width = 0.153061
    base_height = 0.918367

    # Second tier dimensions
    tier2_length = 1.43878
    tier2_height_extrude = 0.229592
    # The second rectangle has dimensions in length and height (XZ plane context)
    # but since we're working in XY plane with Z up, the "height" of the sketch
    # corresponds to the Y dimension (width direction)
    tier2_width = 0.841837  # This is the width of the second tier in Y direction

    # Create the base box
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height, centered=True)
    )

    # On top of the base, create the second tier
    # The second tier is centered at the same XY center, extruded upward
    tier2 = (
        base
        .faces(">Z")
        .workplane()
        .rect(tier2_length, tier2_width)
        .extrude(tier2_height_extrude)
    )

    return tier2

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997852/gpt_generated.stl")