
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_d = 80.0
    outer_r = outer_d / 2.0
    height = 70.0

    # Inner pocket (does not go all the way through)
    wall = 4.0
    inner_r = outer_r - wall
    pocket_depth = height - 6.0  # leave a bottom thickness of 6mm

    # Handle rod
    rod_r = 3.0
    rod_len = outer_d + 10.0  # slightly larger than bucket diameter
    rod_z = height - 10.0     # towards the top

    # --- Outer cylinder (bucket body) ---
    bucket = cq.Workplane("XY").circle(outer_r).extrude(height)

    # --- Inner negative extrusion (pocket) from the top, not through the bottom ---
    bucket = (
        bucket
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(inner_r)
        .cutBlind(-pocket_depth)
    )

    # --- Horizontal rod passing through both sides near the top ---
    rod = (
        cq.Workplane("YZ")
        .workplane(offset=rod_z)
        .circle(rod_r)
        .extrude(rod_len, centered=True)
    )

    final_result = bucket.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997428/gpt_generated.stl")