
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.05964
    width  = 0.56859
    height = 0.26362

    cut_length = length / 4        # ≈ 0.264910 ... but prompt says ≈ 0.206758
    # Use the explicitly stated value from the prompt
    cut_length = 0.206758
    cut_width  = width             # same width as original
    cut_height = height * 3 / 4   # ≈ 0.197715 ... prompt says ≈ 0.186082
    # Use the explicitly stated value from the prompt
    cut_height = 0.186082

    # --- Base rectangular prism (centered at origin) ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Cut-out from the right side ---
    # The cut-out is on the right side (+X direction).
    # It spans the full width (Y), cut_length in X, and cut_height in Z.
    # It should be flush with the right face (+X) and flush with the bottom face (-Z).
    #
    # Right face of base is at x = +length/2
    # Cut starts at x = length/2 - cut_length, ends at x = length/2
    # Bottom of base is at z = -height/2
    # Cut starts at z = -height/2, ends at z = -height/2 + cut_height
    #
    # Center of cut box:
    cut_x = length / 2 - cut_length / 2
    cut_y = 0.0
    cut_z = -height / 2 + cut_height / 2

    cutout = (
        cq.Workplane("XY")
        .center(cut_x, cut_y)
        .box(cut_length, cut_width, cut_height, centered=True)
        .translate((0, 0, cut_z))
    )

    # Perform the cut
    final_result = base.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00031637/gpt_generated.stl")