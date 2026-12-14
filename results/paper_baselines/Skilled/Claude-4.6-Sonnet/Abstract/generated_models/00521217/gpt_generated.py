
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    large_radius = 20.0       # radius of the large cylinder
    large_height = 20.0       # height (length) of the large cylinder

    small_radius = large_radius / 2        # half the diameter => half the radius
    small_height = large_height * 5        # five times the length

    # --- Large cylinder (centered at origin, extends from z=0 to z=large_height) ---
    large_cyl = (
        cq.Workplane("XY")
        .cylinder(large_height, large_radius, centered=(True, True, False))
    )

    # --- Small cylinder placed below the large cylinder ---
    # It should sit on the bottom of the large cylinder (z = 0),
    # extending downward: from z=0 to z=-small_height
    small_cyl = (
        cq.Workplane("XY")
        .cylinder(small_height, small_radius, centered=(True, True, False))
        .translate((0, 0, -small_height))
    )

    # --- Combine both cylinders ---
    final_result = large_cyl.union(small_cyl)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00521217/gpt_generated.stl")