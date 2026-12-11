
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_diameter = 0.503822
    outer_radius = outer_diameter / 2

    inner_diameter = 0.426316
    inner_radius = inner_diameter / 2

    bucket_height = 0.75
    hollow_depth = 0.710526

    rod_diameter = 0.05921
    rod_radius = rod_diameter / 2
    rod_length = 0.631579

    top_margin = 0.049342
    rod_z = bucket_height - top_margin - rod_radius  # center of rod from bottom

    # --- Outer cylinder (bucket body) ---
    bucket = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(bucket_height)
    )

    # --- Inner hollow (cut from top downward) ---
    # The hollow starts at the top face and goes down by hollow_depth
    # leaving a bottom wall of thickness = bucket_height - hollow_depth
    bucket = (
        bucket
        .faces(">Z")
        .workplane()
        .circle(inner_radius)
        .cutBlind(hollow_depth)
    )

    # --- Horizontal rod passing through both sides of the cylinder ---
    # The rod is oriented along the X axis, centered at (0, 0, rod_z)
    # We create it as a cylinder rotated 90 degrees about Y axis
    rod = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, 0, rod_z), rotate=cq.Vector(0, 90, 0))
        .circle(rod_radius)
        .extrude(rod_length / 2, both=True)
    )

    # --- Combine bucket and rod ---
    final_result = bucket.union(rod)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997428/gpt_generated.stl")