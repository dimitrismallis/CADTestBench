
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_h = 40.0                 # base sketch rectangle height (Y)
    rect_w = 2.0 * rect_h         # base sketch rectangle width (X), twice height
    base_thk = 3.0                # "small depth" for base extrusion

    wall_thk = 3.0                # wall thickness
    wall_h = 30.0                 # wall height above the base
    inner_corner_round = 1.0      # small rounded edge for inside corners

    # --- Base ---
    base = (
        cq.Workplane("XY")
        .rect(rect_w, rect_h)
        .extrude(base_thk)
    )

    # --- Walls: sketch two concentric rectangles on top face and extrude up ---
    # Outer rectangle matches base footprint; inner rectangle defines the cavity.
    walls = (
        base
        .faces(">Z").workplane()
        .rect(rect_w, rect_h)
        .rect(rect_w - 2.0 * wall_thk, rect_h - 2.0 * wall_thk)
        .extrude(wall_h)
    )

    # --- Round/chamfer inside vertical edges of the wall (cavity corners) ---
    # Select vertical edges that lie on the inner rectangle (near the cavity corners).
    # We filter by a bounding box around the inner footprint.
    ix = (rect_w - 2.0 * wall_thk) / 2.0
    iy = (rect_h - 2.0 * wall_thk) / 2.0
    eps = 1e-3

    result = (
        walls
        .edges("|Z")
        .filter(
            lambda e: (
                abs(e.Center().x) <= ix + eps and
                abs(e.Center().y) <= iy + eps
            )
        )
        .fillet(inner_corner_round)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998749/gpt_generated.stl")