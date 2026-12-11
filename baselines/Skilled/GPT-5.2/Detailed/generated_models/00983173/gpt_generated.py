
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (inches converted to mm) ---
    IN = 25.4

    plate_side = 1.3125 * IN
    plate_thk  = 0.0625 * IN

    hole_d = 0.05 * IN
    # "near a corner" - choose a small inset from each edge
    hole_inset = 0.10 * IN

    tube_od = 1.0 * IN
    tube_id = 0.9375 * IN
    tube_h  = 0.6875 * IN

    z_shift = 0.03125 * IN

    # --- Base plate ---
    plate = cq.Workplane("XY").rect(plate_side, plate_side).extrude(plate_thk)

    # --- Corner holes (through the plate) ---
    hx = plate_side / 2.0 - hole_inset
    hy = plate_side / 2.0 - hole_inset
    hole_pts = [( hx,  hy), (-hx,  hy), (-hx, -hy), ( hx, -hy)]

    plate = (
        plate.faces(">Z")
        .workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    # --- Hollow cylinder (tube), centered on plate, extending through it ---
    # Place tube so its mid-height is at Z=0, ensuring it intersects the plate (which spans 0..plate_thk)
    tube = (
        cq.Workplane("XY")
        .circle(tube_od / 2.0)
        .circle(tube_id / 2.0)
        .extrude(tube_h, centered=True)
    )

    # --- Assembly union and Z translation ---
    final_result = plate.union(tube).translate((0, 0, z_shift))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00983173/gpt_generated.stl")