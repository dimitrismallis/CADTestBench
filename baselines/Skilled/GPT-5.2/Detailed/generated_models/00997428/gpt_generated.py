
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    outer_d = 0.503822
    outer_r = outer_d / 2.0
    height = 0.75

    inner_d = 0.426316
    inner_r = inner_d / 2.0
    hollow_depth = 0.710526  # does not go through bottom

    rod_d = 0.05921
    rod_r = rod_d / 2.0
    rod_len = 0.631579  # slightly longer than outer diameter

    top_margin = 0.049342
    rod_z = height - top_margin  # measured down from top edge

    # --- Outer cylinder (bucket body) ---
    bucket = cq.Workplane("XY").circle(outer_r).extrude(height)

    # --- Inner hollow (cut from the top down, leaving a bottom thickness) ---
    bucket = (
        bucket
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(inner_r)
        .cutBlind(-hollow_depth)
    )

    # --- Horizontal rod passing through the sides near the top ---
    # Create rod along X axis, centered at origin, then move up to rod_z
    rod = (
        cq.Workplane("YZ")
        .circle(rod_r)
        .extrude(rod_len, centered=True)
        .translate((0, 0, rod_z))
    )

    final_result = bucket.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997428/gpt_generated.stl")