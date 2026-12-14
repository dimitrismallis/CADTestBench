
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the large cylinder
    large_diameter = 0.059646
    large_radius = large_diameter / 2
    large_height = 0.750036

    # Dimensions for the small cylinder
    small_diameter = large_diameter / 2  # approximately 0.029823
    small_radius = small_diameter / 2
    small_height = large_height * 5      # approximately 3.75018

    # Create the large cylinder centered at origin, extending from z=0 to z=large_height
    large_cylinder = (
        cq.Workplane("XY")
        .circle(large_radius)
        .extrude(large_height)
    )

    # Create the small cylinder below the large cylinder
    # It sits on the bottom of the large cylinder, extending downward
    small_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=-small_height)
        .circle(small_radius)
        .extrude(small_height)
    )

    # Combine both cylinders
    result = large_cylinder.union(small_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00521217/gpt_generated.stl")