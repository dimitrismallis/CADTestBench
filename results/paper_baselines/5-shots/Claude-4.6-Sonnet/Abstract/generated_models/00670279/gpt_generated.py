
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define ring parameters
    outer_radius = 15.0   # outer radius of the ring
    inner_radius = 10.0   # inner radius of the ring (hole)
    extrude_length = 50.0 # length to extrude along Y-axis

    # Create the ring profile on the XZ plane (so extrusion goes along Y-axis)
    result = (
        cq.Workplane("XZ")
        .circle(outer_radius)   # outer circle
        .circle(inner_radius)   # inner circle (creates annular/ring profile)
        .extrude(extrude_length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670279/gpt_generated.stl")