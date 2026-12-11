
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    tag_w = 60.0          # overall width (X)
    tag_h = 30.0          # overall height (Y)
    tag_t = 3.0           # thickness (Z)
    top_round_r = 8.0     # rounding radius for the two top corners

    hole_d = 6.0          # cutout diameter
    hole_drop = 6.0       # distance down from the top edge to hole center

    # --- Base tag: rectangle with rounded top corners ---
    # Build a 2D profile in XY, then extrude in +Z.
    profile = (
        cq.Workplane("XY")
        .rect(tag_w, tag_h)
        .vertices(">Y")          # select the two top corners
        .fillet(top_round_r)     # round only the top corners
    )

    tag = profile.extrude(tag_t)

    # --- Circular cutout: centered in X, slightly below the top edge ---
    hole_center_y = (tag_h / 2.0) - hole_drop
    result = (
        tag.faces(">Z")
        .workplane()
        .center(0, hole_center_y)
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670266/gpt_generated.stl")