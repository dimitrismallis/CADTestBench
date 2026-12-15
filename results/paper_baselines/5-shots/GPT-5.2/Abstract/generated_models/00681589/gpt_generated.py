
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    n_points = 5
    outer_r = 30.0
    inner_r = 13.0
    height = 12.0

    # Make each vertex have a slightly different angle by perturbing the
    # nominal angles for the 10 vertices (outer/inner alternating).
    # (Deterministic, not random.)
    base_step = 2.0 * math.pi / (2 * n_points)  # 10 vertices around the circle
    # Small per-vertex angular offsets (radians). Outer and inner vertices differ.
    angle_jitter = np.deg2rad(np.array([0.0, 1.2, -0.8, 1.8, -1.5, 0.6, -1.0, 1.4, -0.6, 0.9]))

    # Also vary radii slightly to emphasize "slightly different" vertices
    outer_scale = np.array([1.00, 1.03, 0.98, 1.05, 0.99])
    inner_scale = np.array([1.00, 0.96, 1.04, 0.97, 1.02])

    # --- Build star polygon points (10 points: outer, inner, outer, inner, ...) ---
    pts = []
    for i in range(2 * n_points):
        is_outer = (i % 2 == 0)
        k = i // 2  # which star arm index (0..4)
        r = (outer_r * outer_scale[k]) if is_outer else (inner_r * inner_scale[k])
        ang = i * base_step + angle_jitter[i]
        x = r * math.cos(ang)
        y = r * math.sin(ang)
        pts.append((x, y))

    # --- Create sketch and extrude ---
    star = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    final_result = star
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681589/gpt_generated.stl")