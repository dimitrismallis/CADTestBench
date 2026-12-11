
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 30.0   # Outer radius of the annulus
    inner_radius = 15.0   # Inner radius (hole)
    height       = 10.0   # Extrusion height

    # Build the annulus (ring) by drawing the outer circle,
    # then subtracting the inner circle, and extruding.
    final_result = (
        cq.Workplane("XY")
        .circle(outer_radius)   # Outer profile
        .circle(inner_radius)   # Inner profile (creates a hole when extruded)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00003801/gpt_generated.stl")