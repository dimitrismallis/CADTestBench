
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Parallelogram defined by base width and a shear (x-offset) for the top edge
    base_w = 80.0
    height_h = 50.0
    shear_x = 25.0
    thickness = 20.0

    # Square hole
    square_side = 25.0

    # --- Build parallelogram profile on XY, then extrude in +Z ---
    # Points are ordered around the perimeter:
    # (0,0) -> (base_w,0) -> (base_w+shear_x,height_h) -> (shear_x,height_h)
    pts = [
        (0.0, 0.0),
        (base_w, 0.0),
        (base_w + shear_x, height_h),
        (shear_x, height_h),
    ]

    solid = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    # --- Cut a square through-hole (negative extrude / remove material) ---
    # Place the square at the center of the top face and cut through all.
    result = (
        solid
        .faces(">Z").workplane()
        .rect(square_side, square_side)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00039365/gpt_generated.stl")