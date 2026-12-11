
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # First (big) cylinder
    big_radius = 30.0
    big_height = 40.0

    # Second cylinder (smaller diameter, larger height)
    small_radius = 20.0
    small_height = 70.0

    # --- Build the first big cylinder ---
    # Centered on XY plane, so it spans from z = -big_height/2 to z = +big_height/2
    big_cyl = cq.Workplane("XY").cylinder(big_height, big_radius)

    # The base of the big cylinder is at z = -big_height / 2
    # We want the second cylinder to connect at the center of that base face,
    # extending downward (in the -Z direction).
    # So the second cylinder's center will be at z = -big_height/2 - small_height/2

    base_z = -big_height / 2.0

    # --- Build the second smaller (but taller) cylinder ---
    # Place its workplane at the base of the big cylinder, extending downward
    small_cyl = (
        cq.Workplane(cq.Plane(origin=(0, 0, base_z), normal=(0, 0, -1)))
        .cylinder(small_height, small_radius)
    )

    # --- Combine both cylinders ---
    final_result = big_cyl.union(small_cyl)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00005161/gpt_generated.stl")