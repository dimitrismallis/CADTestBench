
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base large cylinder
    base_radius = 40      # mm
    base_height = 20      # mm

    # Smaller top cylinder
    top_radius = 30       # mm
    top_height = 15       # mm

    # Create the large base cylinder
    base = (
        cq.Workplane("XY")
        .circle(base_radius)
        .extrude(base_height)
    )

    # Create the smaller cylinder on top of the base
    top = (
        cq.Workplane("XY")
        .workplane(offset=base_height)   # move up to the top face of the base
        .circle(top_radius)
        .extrude(top_height)
    )

    # Combine both cylinders
    result = base.union(top)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00004935/gpt_generated.stl")