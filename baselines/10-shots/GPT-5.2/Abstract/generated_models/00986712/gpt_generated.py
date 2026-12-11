
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 80.0   # X direction (long edge)
    width  = 40.0   # Y direction
    height = 10.0   # extrusion in +Z

    corner_r = 8.0  # radius for the two rounded corners on the same long edge

    hole_d = 4.0
    hole_edge_offset_x = 12.0  # distance from each end along X
    hole_edge_offset_y = 8.0   # distance from the rounded long edge along Y

    # Base sketch: rectangle on XY, then round two corners on the same long edge (top edge, +Y)
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices(">Y")          # selects the two corners on the +Y long edge
        .fillet(corner_r)
        .extrude(height)
    )

    # Two evenly-spaced holes on the same side as the rounded corners (the +Y side),
    # placed near each rounded corner.
    # Use a workplane on the +Y face, with its local X along global X and local Y along global Z.
    holes = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .pushPoints([
            (-length/2 + hole_edge_offset_x, hole_edge_offset_y),
            ( length/2 - hole_edge_offset_x, hole_edge_offset_y),
        ])
        .hole(hole_d)
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00986712/gpt_generated.stl")