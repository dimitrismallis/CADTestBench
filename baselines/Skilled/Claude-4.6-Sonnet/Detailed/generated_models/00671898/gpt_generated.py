
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    total_base_length = 0.676776  # total length along X
    base_width = 0.20312          # depth (Y direction, used as extrude distance)
    extrude_depth = 0.75          # extrusion depth

    # Heights (Z) of peaks and troughs
    peak1_z    = 0.102138   # leftmost peak
    trough1_z  = 0.059507   # trough between peak1 and peak2
    peak2_z    = 0.135891   # center peak (tallest)
    trough2_z  = 0.05773    # trough between peak2 and peak3
    peak3_z    = 0.089704   # rightmost peak

    # X translation offset
    x_offset = -0.349931

    # --- Define the mountain profile points ---
    # We distribute the 5 key X positions (3 peaks + 2 troughs) evenly
    # across the total base length.
    # Points: left_base -> peak1 -> trough1 -> peak2 -> trough2 -> peak3 -> right_base
    # We need to decide X positions for each feature.
    # With 3 mountains and 2 troughs, divide base into 4 equal segments:
    # x0=0, x1=L/4, x2=L/2 (center peak), x3=3L/4, x4=L (but troughs are between peaks)
    # Let's place: peak1 at 1/6, trough1 at 2/6, peak2 at 3/6, trough2 at 4/6, peak3 at 5/6

    L = total_base_length
    x0 = 0.0
    x1 = L * (1.0 / 6.0)   # peak1
    x2 = L * (2.0 / 6.0)   # trough1
    x3 = L * (3.0 / 6.0)   # peak2 (center)
    x4 = L * (4.0 / 6.0)   # trough2
    x5 = L * (5.0 / 6.0)   # peak3
    x6 = L                  # right base end

    # Profile points (X, Z) — base at Z=0
    profile_points = [
        (x0, 0.0),          # bottom-left corner
        (x1, peak1_z),      # first peak
        (x2, trough1_z),    # first trough
        (x3, peak2_z),      # center peak
        (x4, trough2_z),    # second trough
        (x5, peak3_z),      # third peak
        (x6, 0.0),          # bottom-right corner
        (x0, 0.0),          # close back to start
    ]

    # --- Build the 2D profile using CadQuery wire ---
    # We'll draw the profile in the XZ plane (Y=0), then extrude along Y

    # Build the profile as a closed wire in the XY plane of a workplane
    # We treat X as horizontal and Z (height) as Y in the 2D sketch
    # Then we'll work in XZ plane

    # Use the XZ plane so the mountain profile is visible from the front (XZ)
    # and extrude along Y

    pts = profile_points[:-1]  # exclude the repeated closing point

    # Build wire manually using lineTo
    wp = cq.Workplane("XZ")

    # Start the wire
    wire = (
        wp
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0],

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00671898/gpt_generated.stl")