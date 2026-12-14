
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    hex_flat_to_flat = 60.0   # distance across flats of the hexagon
    hex_height = 15.0

    square_side = 30.0
    square_height = 20.0

    # Rotate square so its edges are not parallel to hex edges.
    # Hex edges are at 0°, 60°, 120°... so choose something not a multiple of 30°.
    square_rotation_deg = 15.0

    # Convert hex flat-to-flat to circumradius for CadQuery's polygon(radius, sides)
    # For a regular hexagon: flat-to-flat = sqrt(3) * circumradius
    hex_circumradius = hex_flat_to_flat / math.sqrt(3.0)

    # --- Base hexagon ---
    base = (
        cq.Workplane("XY")
        .polygon(6, hex_circumradius)
        .extrude(hex_height)
    )

    # --- Top rotated square, centered on the same point ---
    top = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfBoundBox")
        .transformed(rotate=(0, 0, square_rotation_deg))
        .rect(square_side, square_side)
        .extrude(square_height)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997785/gpt_generated.stl")