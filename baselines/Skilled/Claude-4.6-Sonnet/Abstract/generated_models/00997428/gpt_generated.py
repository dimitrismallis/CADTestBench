
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_radius = 30.0       # outer radius of the bucket
    inner_radius = 27.0       # inner radius (wall thickness = 3mm)
    bucket_height = 50.0      # total height of the bucket
    hole_depth = 47.0         # depth of the inner hole (leaves 3mm base)

    rod_radius = 2.0          # radius of the handle rod
    rod_length = outer_radius * 2 + 10  # slightly longer than the diameter

    rod_height = bucket_height - 5.0  # near the top of the bucket

    # --- Step 1: Create the outer cylinder (bucket body) ---
    bucket = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(bucket_height)
    )

    # --- Step 2: Cut the inner hole (leaving a solid base) ---
    bucket = (
        bucket
        .faces(">Z")
        .workplane()
        .circle(inner_radius)
        .cutBlind(hole_depth)
    )

    # --- Step 3: Create the horizontal rod passing through both sides ---
    # The rod runs along the X axis, centered on the bucket's axis,
    # placed at rod_height above the base.
    # We use the YZ plane (normal = X axis) so the cylinder extrudes along X.
    rod = (
        cq.Workplane("YZ", origin=(-rod_length / 2, 0, rod_height))
        .circle(rod_radius)
        .extrude(rod_length)
    )

    # --- Combine bucket and rod ---
    final_result = bucket.union(rod)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997428/gpt_generated.stl")