
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the base (larger) cylinder
    # Diameter = 0.567213, so radius = 0.567213 / 2
    base_diameter = 0.567213
    base_radius = base_diameter / 2
    base_height = 0.5625

    # Create the top (smaller) cylinder
    # Diameter = 0.266022, so radius = 0.266022 / 2
    top_diameter = 0.266022
    top_radius = top_diameter / 2
    top_height = 0.1875

    # Build the base cylinder
    result = (
        cq.Workplane("XY")
        .circle(base_radius)
        .extrude(base_height)
    )

    # On the top face of the base cylinder, add the smaller cylinder
    result = (
        result
        .faces(">Z")
        .workplane()
        .circle(top_radius)
        .extrude(top_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00995843/gpt_generated.stl")