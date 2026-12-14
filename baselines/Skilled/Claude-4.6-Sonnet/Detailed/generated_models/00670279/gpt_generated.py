
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    height = 0.26068
    outer_diameter = 1.5
    outer_radius = outer_diameter / 2.0

    # The inner diameter is reduced by 0.013033 from both sides
    # So inner_diameter = outer_diameter - 2 * 0.013033
    reduction = 0.013033
    inner_diameter = outer_diameter - 2 * reduction
    inner_radius = inner_diameter / 2.0

    # --- Create the ring on the XY plane ---
    # The ring is an annulus: outer circle minus inner circle
    ring_profile = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
    )

    # Extrude along Z first to create the ring solid
    ring = ring_profile.extrude(height)

    # --- Extrude along the Y-axis ---
    # To extrude along the Y-axis, we use the XZ plane as the base
    # and sweep/extrude the annular profile along Y.
    # We recreate the profile on the XZ plane and extrude along Y (which is the normal to XZ).

    ring_y = (
        cq.Workplane("XZ")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # The XZ plane extrudes along Y by default (normal to XZ is Y)
    final_result = ring_y

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670279/gpt_generated.stl")