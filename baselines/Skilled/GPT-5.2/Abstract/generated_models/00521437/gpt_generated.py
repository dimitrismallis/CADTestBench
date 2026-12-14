
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Base "thin" rectangle: width ~12x height (within 10-15x requested)
    base_w = 120.0
    base_h = 10.0
    base_t = 4.0  # slight extrusion

    # Two rectangular holes: slightly less than half the base size
    hole_w = 50.0   # < base_w/2 = 60
    hole_h = 4.0    # < base_h/2 = 5
    hole_depth = base_t  # cut through the full thickness

    # Spacing/margins so holes don't touch each other or edges
    edge_margin_x = 8.0
    gap_between_holes = 10.0

    # Compute symmetric hole center positions along X
    # Ensure: left hole right edge <= -gap/2, right hole left edge >= +gap/2
    x_center = (gap_between_holes / 2.0) + (hole_w / 2.0)
    # Also ensure holes stay away from outer edges by at least edge_margin_x
    # (base_w/2 - (x_center + hole_w/2) >= edge_margin_x)
    max_x_center = (base_w / 2.0) - edge_margin_x - (hole_w / 2.0)
    x_center = min(x_center, max_x_center)

    # --- Model ---
    base = cq.Workplane("XY").rect(base_w, base_h).extrude(base_t)

    # Cut two symmetric rectangular holes from the top face
    final_result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(-x_center, 0.0), (x_center, 0.0)])
        .rect(hole_w, hole_h)
        .cutBlind(-hole_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521437/gpt_generated.stl")