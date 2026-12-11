
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Parallelogram defined by base width (along X), height (along Y),
    # and a horizontal shear (top edge shifted in +X relative to bottom).
    base_w = 80.0
    height = 50.0
    shear_x = 25.0

    thickness = 20.0

    # Square hole (centered)
    square_side = 25.0

    # --- Build parallelogram profile on XY and extrude ---
    # Vertices (counter-clockwise):
    # (0,0) -> (base_w,0) -> (base_w+shear_x,height) -> (shear_x,height)
    body = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base_w, 0)
        .lineTo(base_w + shear_x, height)
        .lineTo(shear_x, height)
        .close()
        .extrude(thickness)
    )

    # --- Cut a square through-hole ---
    # Place a workplane on the top face, sketch a square, and cut through all.
    final_result = (
        body
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(square_side, square_side)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00039365/gpt_generated.stl")