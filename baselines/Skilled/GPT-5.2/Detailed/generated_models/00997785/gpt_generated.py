
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    hex_side = 1.50001
    hex_h = 0.409382

    sq_side = 0.867904
    sq_h = 0.272921
    sq_rot_deg = 45.0

    # Regular hexagon: CadQuery polygon() takes a circumscribed diameter.
    # For a regular hexagon, side length s == circumradius R, and diameter D = 2R = 2s.
    hex_diameter = 2.0 * hex_side

    # Base hex prism
    base = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter)
        .extrude(hex_h)
    )

    # Square on top, centered, rotated 45 degrees, extruded upward from the top face
    top = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(sq_side, sq_side)
        .rotate((0, 0, 0), (0, 0, 1), sq_rot_deg)
        .extrude(sq_h, combine=True)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997785/gpt_generated.stl")