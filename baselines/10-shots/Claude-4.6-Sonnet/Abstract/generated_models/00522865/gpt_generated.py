
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_w = 80.0
    base_h = 50.0
    base_extrude = 6.0

    hollow_w = base_w / 2   # 40
    hollow_h = base_h / 2   # 25

    top_w = base_w * 3 / 4  # 60
    top_h = base_h * 3 / 4  # 37.5
    top_extrude = base_extrude / 4  # 1.5

    tiny_w = 6.0
    tiny_h = 4.0
    tiny_extrude = 3.0

    # Offset from center along X (first line of symmetry = X axis, second = Y axis)
    # Place tiny rects on either side of the X-axis (first line of symmetry)
    # and slightly below the Y-axis (second line of symmetry)
    tiny_x_offset = top_w / 4   # 15 — on either side along X
    tiny_y_offset = -top_h / 8  # slightly below center (below Y symmetry line)

    # --- Base rectangle with hollow center ---
    base = (
        cq.Workplane("XY")
        .rect(base_w, base_h)
        .extrude(base_extrude)
    )

    # Cut hollow rectangle from the center of the base
    base = (
        base
        .faces(">Z").workplane()
        .rect(hollow_w, hollow_h)
        .cutThruAll()
    )

    # --- Top rectangle (3/4 size, 1/4 extrusion) centered on top of base ---
    top = (
        cq.Workplane("XY")
        .workplane(offset=base_extrude)
        .rect(top_w, top_h)
        .extrude(top_extrude)
    )

    result = base.union(top)

    # --- Two tiny rectangles on top of the second shape ---
    # Positioned on either side of the first line of symmetry (X axis)
    # and slightly below the second line of symmetry (Y axis)
    z_tiny = base_extrude + top_extrude

    tiny_left = (
        cq.Workplane("XY")
        .workplane(offset=z_tiny)
        .center(-tiny_x_offset, tiny_y_offset)
        .rect(tiny_w, tiny_h)
        .extrude(tiny_extrude)
    )

    tiny_right = (
        cq.Workplane("XY")
        .workplane(offset=z_tiny)
        .center(tiny_x_offset, tiny_y_offset)
        .rect(tiny_w, tiny_h)
        .extrude(tiny_extrude)
    )

    result = result.union(tiny_left).union(tiny_right)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00522865/gpt_generated.stl")