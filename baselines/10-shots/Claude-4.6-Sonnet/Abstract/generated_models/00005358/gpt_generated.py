
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Ring parameters
    outer_radius = 20.0   # outer radius of the ring
    inner_radius = 16.0   # inner radius (creates ~4mm band thickness)
    height = 6.0          # height/thickness of the ring

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)   # outer circle
        .circle(inner_radius)   # inner circle (creates a hole)
        .extrude(height)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00005358/gpt_generated.stl")