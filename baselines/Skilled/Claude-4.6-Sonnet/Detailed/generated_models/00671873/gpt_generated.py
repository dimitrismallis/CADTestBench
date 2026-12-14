
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_length = 0.75
    base_width = 0.658737
    base_height = 0.284211

    step_length = 0.347368
    step_width = 0.658737  # same as base width
    step_height = 0.135789

    # Total height of the profile
    total_height = base_height + step_height

    # We build the 2D side profile in the XZ plane (X = length, Z = height)
    # then extrude along Y (the width direction).
    #
    # Profile vertices (going around counter-clockwise):
    #   Bottom-left:  (0, 0)
    #   Bottom-right: (base_length, 0)
    #   Step corner:  (base_length, base_height)
    #   Step inner:   (step_length, base_height)
    #   Top-right:    (step_length, total_height)
    #   Top-left:     (0, total_height)
    #   Back to:      (0, 0)

    profile = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(base_length, 0)
        .lineTo(base_length, base_height)
        .lineTo(step_length, base_height)
        .lineTo(step_length, total_height)
        .lineTo(0, total_height)
        .close()
    )

    # Extrude along Y axis by the width (base_width == step_width)
    result = profile.extrude(base_width)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00671873/gpt_generated.stl")