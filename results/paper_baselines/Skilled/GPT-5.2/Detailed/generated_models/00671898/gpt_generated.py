
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_total_len = 0.676776
    width_y = 0.20312
    extrude_z = 0.75
    x_translate = -0.349931

    # Key x-positions along the connected base (chosen to span the full base length)
    x0 = 0.0
    x3 = base_total_len

    # Split the base into three connected triangle bases.
    # Center triangle is equilateral: base length == height * 2/sqrt(3)
    h2 = 0.135891
    L2 = 2.0 * h2 / math.sqrt(3.0)

    # Place the equilateral triangle centered in the overall base span
    x1 = (base_total_len - L2) / 2.0
    x2 = x1 + L2

    # Heights at key points (front-view profile)
    h1 = 0.102138
    t12 = 0.059507
    t23 = 0.05773
    h3 = 0.089704

    # Peaks: for side triangles, place peak at mid of their base spans (scalene/acute implied by heights)
    # For the equilateral center triangle, peak is at the midpoint by definition.
    xp1 = (x0 + x1) / 2.0
    xp2 = (x1 + x2) / 2.0
    xp3 = (x2 + x3) / 2.0

    # Build a closed polyline in the XZ plane (front view), then extrude along +Y to the given width.
    # Baseline is z=0 from x0 to x3.
    profile_pts = [
        (x0, 0.0),
        (x0, 0.0),      # start
        (xp1, h1),      # peak 1
        (x1, t12),      # trough between 1 and 2
        (xp2, h2),      # peak 2 (equilateral)
        (x2, t23),      # trough between 2 and 3
        (xp3, h3),      # peak 3
        (x3, 0.0),      # end at baseline
        (x0, 0.0),      # close along baseline
    ]

    mountain = (
        cq.Workplane("XZ")
        .polyline(profile_pts)
        .close()
        .extrude(width_y)  # extrude along +Y
        .translate((x_translate, 0, 0))
    )

    final_result = mountain
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00671898/gpt_generated.stl")