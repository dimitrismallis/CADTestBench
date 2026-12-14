
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the base (larger) rectangle
    base_width = 100
    base_depth = 70
    base_height = 20

    # Dimensions for the top (smaller) rectangle
    top_width = 70
    top_depth = 45
    top_height = 20

    # Create the base rectangle and extrude it
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_depth)
        .extrude(base_height)
    )

    # On top of the base, draw a smaller centered rectangle and extrude upward
    tiered = (
        base
        .faces(">Z")        # Select the top face of the base
        .workplane()         # Set workplane on that face
        .rect(top_width, top_depth)
        .extrude(top_height)
    )

    return tiered

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997852/gpt_generated.stl")