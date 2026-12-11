
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions for the large cylinder
    large_radius = 20       # mm
    large_height = 20       # mm

    # Define dimensions for the small cylinder
    small_radius = large_radius / 2          # half the diameter
    small_height = large_height * 5         # five times the length

    # Create the large cylinder centered at origin, extending from z=0 to z=large_height
    large_cylinder = (
        cq.Workplane("XY")
        .circle(large_radius)
        .extrude(large_height)
    )

    # Create the small cylinder sitting below the large cylinder
    # It extends from z = -small_height to z = 0
    small_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=-small_height)
        .circle(small_radius)
        .extrude(small_height)
    )

    # Combine both cylinders into one solid
    result = large_cylinder.union(small_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00521217/gpt_generated.stl")