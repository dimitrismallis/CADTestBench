
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Prism dimensions
    L = 1.0
    W = 0.1
    H = 1.25

    # "Extrude slightly" amount (small extra height added to the base prism)
    extrude_extra = 0.02

    # Hole dimensions
    hole_L = 0.5
    hole_W = W          # matches prism width
    hole_H = 0.075

    # Hole placement
    bottom_padding = 0.25  # from base of prism (z=0) to bottom of hole

    # Build main solid: create rectangle and extrude, then extrude slightly more
    main = (
        cq.Workplane("XY")
        .rect(L, W)
        .extrude(H)
        .faces(">Z")
        .workplane()
        .rect(L, W)
        .extrude(extrude_extra)
    )

    total_H = H + extrude_extra

    # Cut a rectangular pocket (not through), centered in X, spanning full width in Y
    # Place the pocket close to the bottom with specified bottom padding.
    cut = (
        cq.Workplane("XY")
        .transformed(offset=(0, 0, bottom_padding))
        .box(hole_L, hole_W, hole_H, centered=(True, True, False))
    )

    result = main.cut(cut)

    # Translate slightly for visualization/positioning
    result = result.translate((0.05, 0.05, 0.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521025/gpt_generated.stl")