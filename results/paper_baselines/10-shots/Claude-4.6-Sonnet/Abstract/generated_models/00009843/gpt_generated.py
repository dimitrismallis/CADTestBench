
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Dimensions ---
    # Base rectangle
    base_width = 60.0
    base_depth = 40.0
    base_height = 5.0

    # Second rectangle (narrower on left/right only)
    second_width = 50.0   # smaller width (left/right reduced)
    second_depth = 40.0   # same depth (front/back unchanged)
    second_height = 10.0

    # Trapezoid layer on top
    # The trapezoid is "vertically opposite" (inverted) isosceles trapezoid:
    # bottom edge (at base of trapezoid) is wider than top edge
    # bottom width slightly longer than second rectangle width
    trap_bottom_width = 56.0   # slightly longer than second_width
    trap_top_width = 38.0      # narrower top
    trap_depth = 40.0          # same depth
    trap_height = 15.0

    # --- Layer 1: Base rectangle extruded ---
    layer1 = (
        cq.Workplane("XY")
        .rect(base_width, base_depth)
        .extrude(base_height)
    )

    # --- Layer 2: Second rectangle on top of layer 1 ---
    layer2 = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .rect(second_width, second_depth)
        .extrude(second_height)
    )

    # --- Layer 3: Inverted isosceles trapezoid on top of layer 2 ---
    # An inverted trapezoid: bottom (at z = base_height + second_height) is wider,
    # top (at z = base_height + second_height + trap_height) is narrower.
    z_trap_bottom = base_height + second_height
    z_trap_top = z_trap_bottom + trap_height

    # Build trapezoid profile using a loft between two rectangles
    layer3 = (
        cq.Workplane("XY")
        .workplane(offset=z_trap_bottom)
        .rect(trap_bottom_width, trap_depth)
        .workplane(offset=trap_height)
        .rect(trap_top_width, trap_depth)
        .loft()
    )

    # --- Combine all layers ---
    result = layer1.union(layer2).union(layer3)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00009843/gpt_generated.stl")