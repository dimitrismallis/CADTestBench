
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle dimensions
    base_length = 1.5
    base_width  = 0.153061
    base_height = 0.918367

    # Second tier dimensions
    tier2_length = 1.43878
    tier2_height = 0.841837
    tier2_extrude = 0.229592

    # --- Base box ---
    # Box is centered by default in X and Y, and extends from 0 to base_height in Z
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height, centered=(True, True, False))
    )

    # --- Second tier ---
    # On top of the base, sketch a smaller rectangle centered at the same XY origin
    # The second tier has the same width (Y) as the base but smaller length (X)
    # and a different height (Z extent = tier2_extrude)
    # Note: tier2_height appears to be the Z-height of the profile in the XZ plane,
    # but since we're extruding in Z on top of the base, we use tier2_length x base_width
    # as the footprint and extrude by tier2_extrude.
    # The tier2_height (0.841837) is less than base_height (0.918367), suggesting
    # the second tier rectangle is inset/smaller in the height direction as well.
    # Interpreting: second tier footprint = tier2_length (X) x base_width (Y),
    # extruded upward by tier2_extrude.

    result = (
        base
        .faces(">Z")
        .workplane()
        .rect(tier2_length, base_width)
        .extrude(tier2_extrude)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997852/gpt_generated.stl")