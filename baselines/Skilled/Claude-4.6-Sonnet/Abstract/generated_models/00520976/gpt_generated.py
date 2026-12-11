
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    big_size = 50.0        # Side length of the large square
    small_size = big_size / 5.0  # Side length of the small square (1/5th)
    big_height = 30.0      # Extrusion height of the large square
    cut_depth = big_height # Cut all the way through

    # --- Large square extruded along Z ---
    # Box is centered by default, so it spans from -25 to +25 in X and Y
    large_box = (
        cq.Workplane("XY")
        .rect(big_size, big_size)
        .extrude(big_height)
    )

    # --- Determine corner positions ---
    # Large box top-right corner (in XY) is at (+big_size/2, +big_size/2)
    # Small square top-right corner must coincide with large box top-right corner
    # Small square is centered at:
    #   cx = big_size/2 - small_size/2
    #   cy = big_size/2 - small_size/2
    cx = big_size / 2.0 - small_size / 2.0
    cy = big_size / 2.0 - small_size / 2.0

    # --- Cut the small square chunk from the top face downward ---
    result = (
        large_box
        .faces(">Z")
        .workplane()
        .center(cx, cy)          # Move to the center of the small square
        .rect(small_size, small_size)
        .cutBlind(-cut_depth)    # Negative extrude (cut into the solid)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520976/gpt_generated.stl")