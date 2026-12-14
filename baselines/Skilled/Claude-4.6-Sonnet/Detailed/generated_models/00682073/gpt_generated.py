
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the base rectangular block: 0.75 (length) x 0.5 (width) x 0.75 (height)
    base = cq.Workplane("XY").rect(0.75, 0.5).extrude(0.75)

    # On the top face, sketch a 0.25 x 0.5 rectangle centered in the middle,
    # aligned with the top edge (i.e., centered in X, pushed to the top in Y).
    # The base rect is centered at origin, so it spans:
    #   X: -0.375 to +0.375
    #   Y: -0.25  to +0.25
    # The cutout rect is 0.25 wide (X) and 0.5 deep (Y), aligned with the top edge.
    # "Aligned with the top edge" means its top edge coincides with the top edge of
    # the base (Y = +0.25), so its center in Y is at +0.25 - 0.5/2 = 0.0.
    # It is centered in X, so center X = 0.0.
    # Center of cutout rectangle: (0.0, 0.0) on the top face workplane.

    result = (
        base
        .faces(">Z")
        .workplane()
        .center(0.0, 0.0)
        .rect(0.25, 0.5)
        .cutBlind(0.25)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00682073/gpt_generated.stl")