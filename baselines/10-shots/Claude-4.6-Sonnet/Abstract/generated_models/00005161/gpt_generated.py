
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First (big) cylinder dimensions
    big_radius = 30
    big_height = 40

    # Second cylinder dimensions — slightly smaller diameter, larger height
    small_radius = 22
    small_height = 70

    # Create the first big cylinder centered at origin (Z from -big_height/2 to +big_height/2)
    big_cylinder = (
        cq.Workplane("XY")
        .circle(big_radius)
        .extrude(big_height)
    )

    # Create the second cylinder extending downward from the base of the first cylinder
    # Base of big cylinder is at Z = 0, so second cylinder goes from Z = 0 down to Z = -small_height
    small_cylinder = (
        cq.Workplane("XY")
        .circle(small_radius)
        .extrude(-small_height)
    )

    # Combine both cylinders
    result = big_cylinder.union(small_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00005161/gpt_generated.stl")