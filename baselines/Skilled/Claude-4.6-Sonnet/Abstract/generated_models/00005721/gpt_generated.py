
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define an obtuse scalene triangle
    # All three sides are different lengths (scalene)
    # One angle is greater than 90 degrees (obtuse)

    # Define three vertices of the triangle
    # Place one vertex at origin, one along X axis
    # Third vertex chosen to make it obtuse and scalene

    # Side lengths: a=10, b=6, c=13 (all different → scalene)
    # Using law of cosines to verify obtuse angle:
    # cos(C) = (a² + b² - c²) / (2ab)
    # cos(C) = (100 + 36 - 169) / (120) = -33/120 ≈ -0.275 → C ≈ 106° (obtuse ✓)

    a = 10.0   # base side along X axis
    b = 6.0    # side from origin to third vertex
    c = 13.0   # side from end of base to third vertex

    # Place vertex A at origin, vertex B along X axis
    Ax, Ay = 0.0, 0.0
    Bx, By = a, 0.0

    # Find vertex C using law of cosines
    # cos(angle at A) = (a² + b² - c²) / (2ab)  — angle between sides a and b
    # Actually: angle at A is between side AB (length a) and side AC (length b)
    # cos(A) = (b² + a² - c²) / (2*b*a)  — NO, use standard:
    # In triangle with sides a (BC), b (AC), c (AB):
    # Let's use coordinates directly:
    # AB = a = 10, AC = b = 6, BC = c = 13
    # cos(angle_A) = (AB² + AC² - BC²) / (2 * AB * AC)
    #              = (100 + 36 - 169) / (2 * 10 * 6)
    #              = -33 / 120 ≈ -0.275  → angle_A ≈ 106° (obtuse at A)

    AB = a
    AC = b
    BC = c

    cos_A = (AB**2 + AC**2 - BC**2) / (2 * AB * AC)
    sin_A = math.sqrt(1 - cos_A**2)

    Cx = AC * cos_A
    Cy = AC * sin_A

    # Extrusion thickness (thin flat triangle)
    thickness = 2.0

    # Build the triangle as a closed 2D wire and extrude
    result = (
        cq.Workplane("XY")
        .moveTo(Ax, Ay)
        .lineTo(Bx, By)
        .lineTo(Cx, Cy)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00005721/gpt_generated.stl")