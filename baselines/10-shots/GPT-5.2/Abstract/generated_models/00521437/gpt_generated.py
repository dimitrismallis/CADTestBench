
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base "thin" rectangle: width ~12x height (within 10-15x requested)
    base_w = 120.0
    base_h = 10.0
    base_t = 4.0  # slight extrusion thickness

    # Two symmetric rectangular holes, each slightly less than half the base size
    hole_w = 48.0   # < base_w/2 = 60
    hole_h = 4.0    # < base_h/2 = 5
    hole_depth = base_t + 0.5  # cut through with a small safety margin

    # Spacing/margins so holes don't touch each other or edges
    edge_margin_x = 8.0
    edge_margin_y = 2.0
    gap_between_holes = 10.0

    # Compute hole center positions along X (symmetric about origin)
    # Ensure: left hole right edge <= -gap/2 and right hole left edge >= +gap/2
    x_center = (gap_between_holes / 2.0) + (hole_w / 2.0)

    # Validate constraints (simple guards; adjust parameters if needed)
    if (2 * x_center + hole_w) > (base_w - 2 * edge_margin_x):
        # If too wide, reduce x_center to fit within edge margins
        x_center = max(0.0, (base_w / 2.0) - edge_margin_x - (hole_w / 2.0))

    if hole_h > (base_h - 2 * edge_margin_y):
        hole_h = max(0.1, base_h - 2 * edge_margin_y)

    # --- Build base solid ---
    base = (
        cq.Workplane("XY")
        .rect(base_w, base_h)
        .extrude(base_t)
    )

    # --- Cut two rectangular holes from the top face ---
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(-x_center, 0.0), (x_center, 0.0)])
        .rect(hole_w, hole_h)
        .cutBlind(-hole_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521437/gpt_generated.stl")