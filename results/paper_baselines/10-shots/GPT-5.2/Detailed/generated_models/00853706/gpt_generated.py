
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Regular polygon side lengths
    s1 = 1.15342
    s2 = 0.865066
    s3 = 0.576711

    # Extrusion heights
    h1 = 0.249723
    h2 = 0.199778
    h3 = 0.099889
    h4 = 0.079911

    # Triangle "effective radius" (circumradius) given/derived from side length formula
    # We'll treat this as circumradius to use cq.polygon(3, diameter)
    tri_R = 0.228054

    # Rotations (degrees) to avoid vertex alignment between stacked shapes
    rot1 = 0.0
    rot2 = 11.0
    rot3 = 23.0
    rot4 = 37.0

    # Convert side length -> circumradius for a regular n-gon:
    # s = 2 * R * sin(pi/n)  =>  R = s / (2*sin(pi/n))
    def circumradius_from_side(s, n):
        return s / (2.0 * math.sin(math.pi / n))

    R1 = circumradius_from_side(s1, 6)
    R2 = circumradius_from_side(s2, 6)
    R3 = circumradius_from_side(s3, 6)

    # Build stacked solids
    base = (
        cq.Workplane("XY")
        .polarArray(0, 0, 0, 1)  # no-op; keeps a consistent workplane chain
        .polygon(6, 2.0 * R1)
        .rotate((0, 0, 0), (0, 0, 1), rot1)
        .extrude(h1)
    )

    second = (
        base.faces(">Z").workplane()
        .polygon(6, 2.0 * R2)
        .rotate((0, 0, 0), (0, 0, 1), rot2)
        .extrude(h2)
    )

    third = (
        second.faces(">Z").workplane()
        .polygon(6, 2.0 * R3)
        .rotate((0, 0, 0), (0, 0, 1), rot3)
        .extrude(h3)
    )

    top_triangle = (
        third.faces(">Z").workplane()
        .polygon(3, 2.0 * tri_R)  # diameter = 2R
        .rotate((0, 0, 0), (0, 0, 1), rot4)
        .extrude(h4)
    )

    final_result = top_triangle
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00853706/gpt_generated.stl")