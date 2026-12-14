
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_size = 40       # Square base side length (mm)
    base_depth = 10      # Small extrusion depth along Y axis (mm)
    pillar_width = 20    # Pillar width (~half of base_size)
    pillar_height = 200  # Large extrusion along Y axis (pillar height)

    # Step 1: Create the square base on the X-Z plane, extruded a small amount along Y
    base = (
        cq.Workplane("XZ")
        .rect(base_size, base_size)
        .extrude(base_depth)
    )

    # Step 2: Create the pillar - a smaller rectangle (same length, ~half width)
    # centered at the same location, extruded a large amount along Y
    pillar = (
        cq.Workplane("XZ")
        .rect(base_size, pillar_width)
        .extrude(pillar_height)
    )

    # Combine base and pillar
    result = base.union(pillar)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00522404/gpt_generated.stl")