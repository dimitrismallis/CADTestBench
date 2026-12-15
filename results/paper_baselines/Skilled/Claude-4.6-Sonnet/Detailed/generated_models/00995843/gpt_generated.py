
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    large_diameter = 0.567213
    large_radius = large_diameter / 2
    large_height = 0.5625

    small_diameter = 0.266022
    small_radius = small_diameter / 2
    small_height = 0.1875

    # Create the base (larger) cylinder
    base_cylinder = (
        cq.Workplane("XY")
        .circle(large_radius)
        .extrude(large_height)
    )

    # On the top face of the base cylinder, create the smaller cylinder
    tiered_object = (
        base_cylinder
        .faces(">Z")
        .workplane()
        .circle(small_radius)
        .extrude(small_height)
    )

    return tiered_object

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00995843/gpt_generated.stl")