
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Across-flats sizes (mm)
    af1 = 40.0
    af2 = 28.0
    af3 = 18.0
    tri_af = 12.0  # triangle "diameter" (used as circumscribed circle diameter)

    # Extrusion heights (each slightly less than the one before)
    h1 = 4.0
    h2 = 3.0
    h3 = 2.2
    h4 = 1.6

    # Rotations to ensure no vertices align between stacked shapes
    rot1 = 0.0
    rot2 = 15.0
    rot3 = 30.0
    rot4 = 10.0  # triangle rotation

    # Convert across-flats to circumscribed circle diameter for regular polygons:
    # For a regular n-gon: across_flats = 2 * R * cos(pi/n)  =>  diameter = 2R = across_flats / cos(pi/n)
    def poly_diameter_from_af(n, af):
        return af / math.cos(math.pi / n)

    d1 = poly_diameter_from_af(6, af1)
    d2 = poly_diameter_from_af(6, af2)
    d3 = poly_diameter_from_af(6, af3)
    d4 = poly_diameter_from_af(3, tri_af)

    # --- Build model ---
    result = (
        cq.Workplane("XY")
        # Base hexagon
        .polygon(6, d1).extrude(h1)
        # Second hexagon on top, rotated
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .transformed(rotate=cq.Vector(0, 0, rot2))
        .polygon(6, d2).extrude(h2)
        # Third hexagon on top, rotated differently
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .transformed(rotate=cq.Vector(0, 0, rot3))
        .polygon(6, d3).extrude(h3)
        # Triangle on top, rotated (and not aligned with hex vertices)
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .transformed(rotate=cq.Vector(0, 0, rot4))
        .polygon(3, d4).extrude(h4)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00853706/gpt_generated.stl")