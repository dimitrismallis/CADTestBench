
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    s1 = 1.15342
    h1 = 0.249723

    s2 = 0.865066
    h2 = 0.199778

    s3 = 0.576711
    h3 = 0.099889

    h4 = 0.079911

    # "Effective radius" for an equilateral triangle is interpreted as circumradius R.
    # For an equilateral triangle: side a = sqrt(3) * R  =>  R = a / sqrt(3)
    # The prompt provides R ≈ 0.228054, so we use that directly.
    tri_R = 0.228054
    tri_side = math.sqrt(3.0) * tri_R

    # CadQuery polygon() takes "diameter" (circumdiameter) for regular polygons
    def hex_diameter_from_side(side_len: float) -> float:
        # For a regular hexagon, circumradius R = side length, so diameter = 2*side
        return 2.0 * side_len

    def tri_diameter_from_circumradius(R: float) -> float:
        return 2.0 * R

    # Rotations to avoid vertex alignment between stacked shapes
    # (use different, non-multiple angles)
    rot1 = 0.0
    rot2 = 11.0
    rot3 = 23.0
    rot4 = 37.0

    # --- Build model ---
    base = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter_from_side(s1))
        .rotate((0, 0, 0), (0, 0, 1), rot1)
        .extrude(h1)
    )

    second = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .polygon(6, hex_diameter_from_side(s2))
        .rotate((0, 0, 0), (0, 0, 1), rot2)
        .extrude(h2)
    )

    third = (
        second
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .polygon(6, hex_diameter_from_side(s3))
        .rotate((0, 0, 0), (0, 0, 1), rot3)
        .extrude(h3)
    )

    final_result = (
        third
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .polygon(3, tri_diameter_from_circumradius(tri_R))
        .rotate((0, 0, 0), (0, 0, 1), rot4)
        .extrude(h4)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00853706/gpt_generated.stl")