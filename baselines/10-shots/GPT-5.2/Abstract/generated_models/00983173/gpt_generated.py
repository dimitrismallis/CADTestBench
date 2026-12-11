
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    plate_size = 60.0      # square side length
    plate_thk  = 4.0       # slight extrusion thickness

    hole_d = 2.0           # tiny corner holes
    corner_margin = 6.0    # distance in from each edge to hole center

    cyl_od = 24.0          # hollow cylinder outer diameter
    cyl_id = 16.0          # hollow cylinder inner diameter
    cyl_h  = plate_thk + 10.0  # ensure it extends through the plate

    # --- Base square plate ---
    plate = cq.Workplane("XY").box(plate_size, plate_size, plate_thk)

    # --- Four tiny holes near corners (through the plate) ---
    plate = (
        plate.faces(">Z").workplane()
        .rect(plate_size - 2 * corner_margin, plate_size - 2 * corner_margin, forConstruction=True)
        .vertices()
        .hole(hole_d)
    )

    # --- Hollow cylinder centered to intersect the plate in the middle ---
    # Place cylinder so it spans beyond both faces of the plate (through-cut intersection)
    cyl = (
        cq.Workplane("XY")
        .circle(cyl_od / 2.0)
        .circle(cyl_id / 2.0)
        .extrude(cyl_h, centered=True)
    )

    final_result = plate.union(cyl)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00983173/gpt_generated.stl")