
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Vertical rectangle (stem of T)
    stem_length = 0.036   # length (X direction)
    stem_width  = 0.0135  # width (Y direction)
    stem_height = 0.9     # extrusion height (Z direction)

    # Horizontal rectangle (crossbar of T)
    cross_length = 0.24   # length (Y direction)
    cross_width  = 0.0135 # width (X direction)
    cross_extrude = 0.036 # extrusion depth (Z direction)

    # Position: crossbar sits 0.15 m below the top of the stem
    # So the crossbar bottom face is at Z = stem_height - 0.15 - cross_extrude
    # and top face is at Z = stem_height - 0.15
    cross_z_top    = stem_height - 0.15
    cross_z_bottom = cross_z_top - cross_extrude

    # --- Stem (vertical rectangle extruded along Z) ---
    stem = (
        cq.Workplane("XY")
        .rect(stem_length, stem_width)
        .extrude(stem_height)
    )

    # --- Crossbar (horizontal rectangle extruded along Z) ---
    # The crossbar is centered on the stem in X, and centered in Y on the stem center.
    # It spans cross_length in Y and cross_width in X.
    # We place its workplane at cross_z_bottom and extrude upward by cross_extrude.
    crossbar = (
        cq.Workplane("XY", origin=(0, 0, cross_z_bottom))
        .rect(cross_width, cross_length)
        .extrude(cross_extrude)
    )

    # --- Combine stem and crossbar ---
    final_result = stem.union(crossbar)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998300/gpt_generated.stl")