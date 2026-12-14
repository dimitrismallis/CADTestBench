
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (given in "units"; CadQuery uses mm by default, but we keep units as-is) ---
    base_len = 0.9375
    base_wid = 1.5
    base_h   = 0.375

    arm_short_len = 0.234375
    arm_height_y  = 0.328125  # interpreted as the L-profile "thickness" in Y on the top face
    arm_long_len  = base_len  # other arm uses the base length

    # Choose a reasonable extrusion height for the L-block (not specified in prompt)
    l_extrude_h = 0.328125

    # --- Base block (box is centered by default on XY, with Z centered at 0) ---
    base = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)

    # --- L-shaped sketch on top face, aligned to one corner ---
    # We'll align to the +X,+Y corner of the base top face.
    # Build the L as union of two rectangles:
    # 1) Long arm: length = base_len along X, thickness = arm_height_y along Y
    # 2) Short arm: length = arm_short_len along X, thickness = base_wid along Y
    #
    # Both rectangles share the same outer corner at (+base_len/2, +base_wid/2).
    top_l = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        # Long arm (along X, thin in Y), anchored at +X,+Y corner
        .center(0, 0)
        .moveTo(base_len/2 - base_len/2, base_wid/2 - arm_height_y/2)  # center of long arm
        .rect(base_len, arm_height_y, centered=True)
        # Short arm (along Y full width, short in X), anchored at +X,+Y corner
        .moveTo(base_len/2 - arm_short_len/2, base_wid/2 - base_wid/2)  # center of short arm
        .rect(arm_short_len, base_wid, centered=True)
        .extrude(l_extrude_h, combine=True)
    )

    # --- Ensure entire structure is centered by translating vertically by half the base height ---
    # (As requested, even though the base created with centered=True is already centered in Z.)
    final_result = top_l.translate((0, 0, base_h / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998012/gpt_generated.stl")