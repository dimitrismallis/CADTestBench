
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    outer_d = 0.503822
    outer_r = outer_d / 2.0
    height = 0.75

    inner_d = 0.426316
    inner_r = inner_d / 2.0
    inner_cut_depth = 0.710526  # negative extrude down from top, leaving a bottom thickness

    rod_d = 0.05921
    rod_r = rod_d / 2.0
    rod_len = 0.631579  # slightly longer than outer diameter
    top_margin = 0.049342

    # Outer cylinder (bucket body)
    bucket = (
        cq.Workplane("XY")
        .circle(outer_r)
        .extrude(height)
    )

    # Inner hollow cut: start from the top face and cut downward, not through the bottom
    bucket = (
        bucket
        .faces(">Z").workplane()
        .circle(inner_r)
        .cutBlind(-inner_cut_depth)
    )

    # Horizontal rod through the sides, near the top
    # Place rod axis along X, located at Z = height - top_margin
    rod_z = height - top_margin
    rod = (
        cq.Workplane("YZ")          # normal is X, so extrude makes a rod along X
        .workplane(offset=0)        # keep explicit for clarity
        .center(0, rod_z)           # (Y, Z) on YZ plane
        .circle(rod_r)
        .extrude(rod_len, both=True)
    )

    final_result = bucket.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997428/gpt_generated.stl")