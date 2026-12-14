
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_length = 1.5
    plate_width  = 1.37143   # ≈ 2/3 * 1.5 * (some factor) — given directly
    plate_height = 0.078171

    groove_length = 0.085714  # groove width along X
    groove_height = plate_height  # spans full height

    # Groove starts at 0.685714 from the left edge of the plate
    groove_start_x = 0.685714  # from left edge
    # Center of groove in X (plate centered at origin, so left edge is at -plate_length/2)
    left_edge_x = -plate_length / 2.0
    groove_center_x = left_edge_x + groove_start_x + groove_length / 2.0

    # --- Build the rectangular plate ---
    # Plate centered at origin in XY, extruded in Z
    plate = (
        cq.Workplane("XY")
        .rect(plate_length, plate_width)
        .extrude(plate_height)
    )

    # --- Create the slotted groove ---
    # The groove is a rectangular slot cut through the plate along Y (full width)
    # It is positioned at groove_center_x in X, centered in Y, spanning full height in Z
    # We cut it from the front face (YZ plane at the groove X position)
    # The groove runs through the full width (Y direction) of the plate

    groove = (
        cq.Workplane("XY")
        .center(groove_center_x, 0)
        .rect(groove_length, plate_width)
        .extrude(plate_height)
    )

    # Subtract the groove from the plate
    final_result = plate.cut(groove)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00996962/gpt_generated.stl")