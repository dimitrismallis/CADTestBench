
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the main rectangular block
    main_width = 60   # X dimension
    main_depth = 30   # Y dimension
    main_height = 40  # Z (extrusion height)

    # Cutout rectangle: larger side (width) is ~2/3 of main_width
    cutout_width = main_width * (2 / 3)   # ~40mm
    cutout_depth = main_depth             # same depth as main block (full depth cutout)
    cutout_height = main_height * 0.65    # cutout goes ~65% down from the top

    # Create the main rectangular block
    result = (
        cq.Workplane("XY")
        .box(main_width, main_depth, main_height, centered=[True, True, False])
    )

    # Create the cutout on the top face, centered in X and Y,
    # connected to the top edge (so it cuts downward from the top)
    result = (
        result
        .faces(">Z")           # select the top face
        .workplane()           # set workplane on top face
        .center(0, 0)          # center of the top face
        .rect(cutout_width, cutout_depth)
        .cutBlind(-cutout_height)  # cut downward into the block
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00682073/gpt_generated.stl")