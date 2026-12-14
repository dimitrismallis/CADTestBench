
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the base (larger) rectangle
    base_length = 120.0
    base_width = 60.0
    base_height = 20.0

    # Dimensions for the upper (smaller) rectangle
    upper_length = 120.0
    upper_width = 30.0
    upper_height = 20.0

    # Hole diameter
    hole_diameter = 15.0

    # Create the base rectangular block (centered at origin)
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # The upper block has the same length but smaller width.
    # Place it at one end of the base block (aligned to one side in Y).
    # Base block spans Y from -base_width/2 to +base_width/2.
    # Upper block spans Y from (base_width/2 - upper_width) to base_width/2.
    # Center of upper block in Y: base_width/2 - upper_width/2
    upper_y_center = base_width / 2.0 - upper_width / 2.0

    upper = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .center(0, upper_y_center)
        .rect(upper_length, upper_width)
        .extrude(upper_height)
    )

    # Combine base and upper blocks
    result = base.union(upper)

    # Create a circular hole through both blocks at the center of the upper block.
    # The hole center in XY is (0, upper_y_center).
    # The hole must pass through both blocks, so total depth = base_height + upper_height.
    # We drill from the top of the upper block downward through everything.
    total_height = base_height + upper_height

    result = (
        result
        .faces(">Z")
        .workplane()
        .center(0, upper_y_center)
        .hole(hole_diameter, total_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998843/gpt_generated.stl")