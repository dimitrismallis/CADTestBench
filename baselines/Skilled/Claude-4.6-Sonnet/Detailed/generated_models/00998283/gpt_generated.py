
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 0.3       # bottom edge of trapezium
    top_length  = 0.225     # top edge of trapezium
    trap_height = 0.1875    # height of trapezium (in 2D)
    extrude_len = 0.75      # extrusion length along Y axis

    # --- Derived values ---
    half_base = base_length / 2.0
    half_top  = top_length  / 2.0
    half_h    = trap_height / 2.0

    # Isosceles trapezium vertices (centered at origin):
    #   Bottom edge at y = -half_h, top edge at y = +half_h
    #   Bottom: (-half_base, -half_h) to (+half_base, -half_h)
    #   Top:    (-half_top,  +half_h) to (+half_top,  +half_h)

    # Build the trapezium profile on the XZ plane so that
    # extrusion goes along Y (the long axis of the prism).
    # We draw the profile in 2D on the XZ plane:
    #   X axis  → width direction
    #   Z axis  → height direction (trap_height)
    #   Y axis  → extrusion direction (extrude_len)

    # Use the XZ workplane so the profile sits in XZ and extrudes along Y.
    result = (
        cq.Workplane("XZ")
        .moveTo(-half_base, -half_h)          # bottom-left
        .lineTo( half_base, -half_h)          # bottom-right
        .lineTo( half_top,   half_h)          # top-right
        .lineTo(-half_top,   half_h)          # top-left
        .close()                              # back to bottom-left
        .extrude(extrude_len)                 # extrude along Y axis
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998283/gpt_generated.stl")