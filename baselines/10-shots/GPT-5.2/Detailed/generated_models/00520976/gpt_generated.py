
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given in the prompt)
    base_size = 0.75
    base_height = 0.25

    cut_size = 0.15  # ~1/5 of 0.75
    cut_depth = 0.5  # negative extrude depth (cut down)

    # Base block: 0.75 x 0.75, extruded to 0.25
    base = (
        cq.Workplane("XY")
        .rect(base_size, base_size)
        .extrude(base_height)
    )

    # Place a smaller square on the top face such that top-right corners touch.
    # With the base centered at origin, its top-right corner is at (base_size/2, base_size/2).
    # Center of the small square must be offset left/down by half its size from that corner.
    dx = base_size / 2 - cut_size / 2
    dy = base_size / 2 - cut_size / 2

    result = (
        base
        .faces(">Z").workplane()
        .center(dx, dy)
        .rect(cut_size, cut_size)
        .cutBlind(-cut_depth)  # cut downward from the top face
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520976/gpt_generated.stl")