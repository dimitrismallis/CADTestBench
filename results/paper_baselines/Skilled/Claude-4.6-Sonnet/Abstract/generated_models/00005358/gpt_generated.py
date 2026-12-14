
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Ring Parameters ---
    outer_radius = 10.0   # outer radius of the ring
    inner_radius = 8.0    # inner radius (determines band thickness)
    height       = 3.0    # height/width of the ring band

    # Create the ring by extruding an annular (donut) cross-section profile
    # Draw outer circle, then subtract inner circle to form the annulus
    ring = (
        cq.Workplane("XY")
        .circle(outer_radius)          # outer boundary
        .circle(inner_radius)          # inner boundary (creates a hole)
        .extrude(height)               # extrude upward to form the band
    )

    # Center the ring vertically around Z=0
    ring = ring.translate((0, 0, -height / 2))

    return ring

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00005358/gpt_generated.stl")