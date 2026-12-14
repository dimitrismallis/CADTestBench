
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    W = 120.0        # width of the outer rectangle
    H = 60.0         # height of the outer rectangle (W = 2*H)
    D = H / 4.0      # extrusion depth = 1/4 of height = 15.0

    # Hole dimensions
    hole_w = W * 5 / 12   # ~50.0
    hole_h = H * 7 / 10   # ~42.0

    # Gap between the two holes and from edges
    # Two holes side by side, symmetric about vertical centerline
    # Total width used by holes: 2 * hole_w
    # Remaining width: W - 2 * hole_w = 120 - 100 = 20
    # Split evenly: 20/3 per gap (left edge, middle, right edge)
    gap = (W - 2 * hole_w) / 3.0   # ~6.667

    # Hole centers (symmetric about x=0)
    # Left hole center x: -W/2 + gap + hole_w/2
    # Right hole center x: +W/2 - gap - hole_w/2
    hole_cx_left  = -W / 2 + gap + hole_w / 2
    hole_cx_right =  W / 2 - gap - hole_w / 2

    # Hole center y: centered vertically
    hole_cy = 0.0

    # Corner radius for rounded holes
    corner_r = min(hole_w, hole_h) * 0.1   # 10% of smaller hole dimension

    # --- Build the sketch using the Sketch API ---
    s = (
        cq.Sketch()
        # Outer rectangle
        .rect(W, H)
        # Left hole (subtract)
        .push([(hole_cx_left, hole_cy)])
        .rect(hole_w, hole_h, mode="s")
        .reset()
        # Right hole (subtract)
        .push([(hole_cx_right, hole_cy)])
        .rect(hole_w, hole_h, mode="s")
        .reset()
        # Fillet the inner hole edges
        # Select vertices of the holes and fillet them
        .vertices(">X[-2] or >X[-3] or <X[1] or <X[2]")
        .fillet(corner_r)
        .reset()
    )

    # --- Extrude ---
    final_result = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(D)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997878/gpt_generated.stl")