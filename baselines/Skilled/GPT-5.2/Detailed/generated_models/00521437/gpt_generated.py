
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_len = 0.03547     # X
    base_wid = 1.27689     # Y
    base_h   = 0.14188     # Z

    hole_len = 0.03547     # X (same as base, but we will inset slightly so it doesn't touch edges)
    hole_wid = 0.5677508   # Y
    hole_dep = 0.094585    # Z (cut depth)

    pad_between = 0.047292
    y_offset = 0.111555

    # --- Build base plate (centered at origin) ---
    plate = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)

    # --- Compute safe hole size/placement so holes do not touch each other or outer edges ---
    # Keep a small margin in X so the cut doesn't coincide with the side faces.
    x_margin = max(1e-4, 0.05 * base_len)
    safe_hole_len = min(hole_len, base_len - 2 * x_margin)

    # Place two holes symmetrically along Y with specified padding between them.
    # Centers are separated by (hole_wid + pad_between).
    y_center = (hole_wid + pad_between) / 2.0

    # Ensure holes stay inside the base in Y with a small margin.
    y_margin = max(1e-4, 0.02 * base_wid)
    max_center_allowed = (base_wid / 2.0) - (hole_wid / 2.0) - y_margin
    if y_center > max_center_allowed:
        # If the requested padding/size would violate margins, clamp inward.
        y_center = max_center_allowed

    # --- Cut two rectangular pockets from the top face (negative extrude / cutBlind) ---
    result = (
        plate
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(0, -y_center), (0, y_center)])
        .rect(safe_hole_len, hole_wid)
        .cutBlind(hole_dep)
    )

    # --- Translate: centered in Z (already centered), and offset in Y by 0.111555 ---
    final_result = result.translate((0, y_offset, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521437/gpt_generated.stl")