
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    plate_len = 120.0
    plate_wid = 40.0
    plate_thk = 4.0

    cut_size = 14.0          # square cutout size
    cut_corner_r = 2.5       # rounded edges (corner radius) of the square cutout
    cut_depth = plate_thk    # negative extrude depth (through cut)

    # --- Base plate: sketch long rectangle then extrude ---
    plate = (
        cq.Workplane("XY")
        .rect(plate_len, plate_wid)
        .extrude(plate_thk)
    )

    # --- Two rounded-square cutouts at two corners along the longer edge ---
    # Place them at the two corners on the +Y long edge: (±L/2, +W/2)
    # Use a rounded rectangle (square) profile and cut downwards from the top face.
    cut_centers = [
        ( plate_len/2 - cut_size/2,  plate_wid/2 - cut_size/2),  # near +X, +Y corner
        (-plate_len/2 + cut_size/2,  plate_wid/2 - cut_size/2),  # near -X, +Y corner
    ]

    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints(cut_centers)
        .rect(cut_size, cut_size)
        .vertices()
        .fillet(cut_corner_r)          # rounds the square sketch corners
        .cutBlind(-cut_depth)          # negative extrude to create cutouts
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998088/gpt_generated.stl")