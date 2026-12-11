
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    hex_side_length = 0.61859       # Side length of the hexagon
    hex_extrude_height = 0.214286   # Height of the hexagonal head
    bolt_diameter = 0.321427        # Diameter of the bolt (cylindrical shaft)
    bolt_extrude_height = 0.75025   # Height of the bolt shaft

    # Step 1: Create the hexagonal head
    # A regular hexagon with side length s has an "inscribed circle" radius = s * sqrt(3)/2
    # CadQuery's polygon(nSides, diameter) uses the diameter of the circumscribed circle
    # For a regular hexagon, circumscribed circle diameter = 2 * side_length
    hex_circumscribed_diameter = 2 * hex_side_length

    hex_head = (
        cq.Workplane("XY")
        .polygon(6, hex_circumscribed_diameter)
        .extrude(hex_extrude_height)
    )

    # Step 2: Create the bolt shaft (cylinder) extruded downward from the bottom of the hex head
    # The bolt is centered at the same XY origin, extruded in the -Z direction
    bolt_shaft = (
        cq.Workplane("XY")
        .circle(bolt_diameter / 2)
        .extrude(-bolt_extrude_height)
    )

    # Step 3: Combine the hexagonal head and the bolt shaft
    final_result = hex_head.union(bolt_shaft)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00689964/gpt_generated.stl")