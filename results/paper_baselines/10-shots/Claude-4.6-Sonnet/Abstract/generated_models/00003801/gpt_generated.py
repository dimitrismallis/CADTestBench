
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define annulus dimensions
    outer_radius = 30.0  # Outer radius in mm
    inner_radius = 15.0  # Inner radius in mm
    height       = 10.0  # Extrusion height in mm

    # Create the annulus (ring) by drawing two concentric circles
    # and extruding the region between them
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)   # Outer boundary
        .circle(inner_radius)   # Inner boundary (creates a hole)
        .extrude(height)        # Extrude to form a hollow cylinder / annulus
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00003801/gpt_generated.stl")