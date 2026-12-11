
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 10.0   # Outer radius of the ring
    inner_radius = 6.0    # Inner radius of the ring (hole)
    extrude_length = 40.0 # Length to extrude along Y-axis

    # Create the ring profile on the XZ plane (so extrusion goes along Y-axis)
    # The ring is an annulus: outer circle minus inner circle
    ring_profile = (
        cq.Workplane("XZ")
        .circle(outer_radius)   # Outer circle
        .circle(inner_radius)   # Inner circle (creates a hole)
        .extrude(extrude_length)
    )

    final_result = ring_profile
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670279/gpt_generated.stl")