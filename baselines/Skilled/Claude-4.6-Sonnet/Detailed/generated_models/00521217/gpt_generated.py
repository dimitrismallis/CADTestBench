
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    large_diameter = 0.059646
    large_radius = large_diameter / 2.0       # 0.029823
    large_height = 0.750036

    small_diameter = large_diameter / 2.0     # 0.029823
    small_radius = small_diameter / 2.0       # 0.0149115
    small_height = large_height * 5.0         # 3.75018

    # --- Large cylinder (centered at origin, extends from -large_height/2 to +large_height/2) ---
    large_cylinder = (
        cq.Workplane("XY")
        .cylinder(large_height, large_radius)
    )

    # --- Small cylinder positioned below the large cylinder ---
    # Bottom of large cylinder is at Z = -large_height / 2
    # Small cylinder should sit below, so its top face aligns with the bottom of the large cylinder
    # Small cylinder center Z = -large_height/2 - small_height/2
    small_center_z = -large_height / 2.0 - small_height / 2.0

    small_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=small_center_z)
        .cylinder(small_height, small_radius)
    )

    # --- Combine both cylinders ---
    final_result = large_cylinder.union(small_cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521217/gpt_generated.stl")