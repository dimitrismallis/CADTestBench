
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    hex_side = 1.50001
    hex_height = 0.409382

    sq_side = 0.867904
    sq_height = 0.272921
    sq_rotation_deg = 45.0  # rotate so edges are not parallel to hex edges

    # Regular hexagon: CadQuery polygon expects the circumscribed radius.
    # For a regular hexagon, circumradius == side length.
    hex_radius = hex_side

    base = (
        cq.Workplane("XY")
        .polygon(6, 2.0 * hex_radius)  # polygon takes diameter
        .extrude(hex_height)
    )

    top = (
        base.faces(">Z")
        .workplane()
        .transformed(rotate=(0, 0, sq_rotation_deg))
        .rect(sq_side, sq_side)
        .extrude(sq_height)
    )

    return top

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997785/gpt_generated.stl")