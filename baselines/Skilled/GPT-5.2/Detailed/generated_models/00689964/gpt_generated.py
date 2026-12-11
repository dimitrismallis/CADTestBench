
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    hex_side = 0.61859
    head_height = 0.214286

    bolt_diam = 0.321427
    bolt_len = 0.75025

    # Regular hexagon: CadQuery polygon uses circumscribed circle diameter.
    # For a regular hexagon, side length s == circumradius R, and diameter D = 2R = 2s.
    hex_diameter = 2.0 * hex_side

    # --- Build head (hex prism) ---
    head = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter)
        .extrude(head_height)
    )

    # --- Build bolt (cylindrical shank) from the top face of the head ---
    result = (
        head
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(bolt_diam / 2.0)
        .extrude(bolt_len)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00689964/gpt_generated.stl")