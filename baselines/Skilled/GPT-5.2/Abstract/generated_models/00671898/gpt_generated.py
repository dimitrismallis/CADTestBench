
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Shared baseline from x=0 to x=total_len at y=0
    b1 = 35.0   # left triangle base length
    b2 = 40.0   # center (equilateral) triangle base length
    b3 = 30.0   # right triangle base length

    # Heights (choose acute scalene side triangles)
    h1 = 28.0
    h3 = 22.0

    # Apex x positions within each base segment (not centered -> scalene)
    # Keep within (0, base) to ensure triangle is well-formed
    apex1_x = 12.0
    apex3_x = 18.0

    # Extrusion thickness
    thickness = 20.0

    # --- Derived geometry ---
    # Center equilateral triangle height
    h2 = (math.sqrt(3) / 2.0) * b2

    # Segment x offsets
    x0 = 0.0
    x1 = x0 + b1
    x2 = x1 + b2
    x3 = x2 + b3

    # Triangle vertices (2D, in XY plane)
    # Left scalene acute triangle
    L_A = (x0, 0.0)
    L_B = (x1, 0.0)
    L_C = (x0 + apex1_x, h1)

    # Center equilateral triangle
    C_A = (x1, 0.0)
    C_B = (x2, 0.0)
    C_C = (x1 + b2 / 2.0, h2)

    # Right scalene acute triangle
    R_A = (x2, 0.0)
    R_B = (x3, 0.0)
    R_C = (x2 + apex3_x, h3)

    # --- Build profile as union of three triangles, then extrude ---
    wp = cq.Workplane("XY")

    left = (
        wp
        .polyline([L_A, L_B, L_C])
        .close()
    )

    center = (
        cq.Workplane("XY")
        .polyline([C_A, C_B, C_C])
        .close()
    )

    right = (
        cq.Workplane("XY")
        .polyline([R_A, R_B, R_C])
        .close()
    )

    profile = left.union(center).union(right)

    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00671898/gpt_generated.stl")