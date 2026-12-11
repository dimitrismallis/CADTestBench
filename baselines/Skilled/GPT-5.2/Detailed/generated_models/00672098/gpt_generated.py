
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.337772   # X
    width  = 0.75       # Y
    height = 0.021792   # Z (base thickness)

    margin = 0.01816    # margin on left/right sides and on the "top" (positive Y)

    # Extrude amount for the U-shaped sketch (small additional height)
    u_extrude = 0.01

    # Inner cutout dimensions:
    # - leave margin on left and right => inner length reduced by 2*margin
    # - leave margin on top only; open at bottom => inner width reduced by margin
    inner_length = length - 2.0 * margin
    inner_width  = width - margin

    # Center of the inner rectangle:
    # Keep it centered in X, but shift in -Y so that the top margin is preserved
    # Top edge of outer is at +width/2. Top edge of inner should be at +width/2 - margin.
    # Therefore inner center Y = (top_inner - inner_width/2) = (width/2 - margin) - (inner_width/2)
    inner_center_y = (width / 2.0 - margin) - (inner_width / 2.0)

    # --- Build base block ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Create U-shaped feature on top face and extrude it upward ---
    u_feature = (
        base
        .faces(">Z").workplane()
        .rect(length, width)  # outer profile (same as base footprint)
        .rect(inner_length, inner_width, centered=True)  # will be moved before cutting
        .moveTo(0, inner_center_y)  # move pen for the *next* wire; so instead, build inner separately
    )

    # Build the U as: outer rectangle minus inner rectangle (shifted)
    u_sketch = (
        cq.Workplane("XY")
        .rect(length, width)
        .moveTo(0, inner_center_y).rect(inner_length, inner_width)
    )

    # Extrude the U sketch on top of the base
    final_result = (
        base
        .faces(">Z").workplane()
        .placeSketch(u_sketch)
        .extrude(u_extrude, combine=True)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672098/gpt_generated.stl")