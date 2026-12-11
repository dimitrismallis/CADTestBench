
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width = 20.0
    length = width * 1.5        # length ≈ 1.5 × width  → 30 mm
    base_height = 2.0           # "marginally extruded" base plate
    rod_height = length * 3.0   # rod height = 3 × length → 90 mm
    rod_size = 2.0              # small square cross-section for the rod

    # --- Base plate (marginally extruded rectangle) ---
    # centered=False so the corner sits at the origin, making it easy to
    # place the rod exactly at a corner.
    base = (
        cq.Workplane("XY")
        .box(length, width, base_height, centered=False)
    )

    # --- Small rectangular rod at the (0, 0) corner of the top face ---
    # The rod is offset slightly inward by half its own size so it sits
    # flush with the outer corner of the base plate.
    rod = (
        cq.Workplane("XY")
        .box(rod_size, rod_size, base_height + rod_height, centered=False)
    )

    # --- Combine base and rod ---
    final_result = base.union(rod)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00019066/gpt_generated.stl")