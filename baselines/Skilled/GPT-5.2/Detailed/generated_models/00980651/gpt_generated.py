
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    side_len = 1.47802          # hex side length
    hex_h = 0.5                 # hex extrusion height

    cyl_d = 1.2                 # cylinder diameter
    cyl_h = 0.25                # cylinder height (half of hex_h)

    # Regular hexagon: CadQuery polygon() takes the diameter of the circumscribed circle.
    # For a regular hexagon, circumradius R = side length, so circumscribed diameter = 2*side_len.
    hex_diameter = 2.0 * side_len

    # --- Build hex prism ---
    hex_prism = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter)
        .extrude(hex_h)
    )

    # --- Build cylinder on top face, centered ---
    result = (
        hex_prism
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h, combine=True)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00980651/gpt_generated.stl")