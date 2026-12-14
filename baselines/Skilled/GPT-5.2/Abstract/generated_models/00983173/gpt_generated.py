
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    plate_size = 60.0
    plate_thk  = 4.0

    hole_d = 3.0
    hole_edge_margin = 6.0  # distance from each outer edge

    tube_od = 24.0
    tube_id = 16.0
    tube_h  = plate_thk + 10.0  # ensure it extends through the plate

    # --- Base plate (square, slightly extruded) ---
    plate = cq.Workplane("XY").rect(plate_size, plate_size).extrude(plate_thk)

    # --- Four tiny holes near corners (through the plate) ---
    x = plate_size / 2.0 - hole_edge_margin
    y = plate_size / 2.0 - hole_edge_margin
    plate = (
        plate.faces(">Z")
        .workplane()
        .pushPoints([( x,  y), (-x,  y), (-x, -y), ( x, -y)])
        .hole(hole_d)
    )

    # --- Hollow cylinder (tube) intersecting the plate center, extending through it ---
    tube = (
        cq.Workplane("XY")
        .circle(tube_od / 2.0)
        .circle(tube_id / 2.0)
        .extrude(tube_h, centered=True)  # centered about Z=0 so it passes through the plate
    )

    final_result = plate.union(tube)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00983173/gpt_generated.stl")