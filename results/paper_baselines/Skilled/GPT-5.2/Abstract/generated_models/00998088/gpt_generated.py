
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    plate_L = 120.0   # length (X)
    plate_W = 40.0    # width  (Y)
    plate_T = 4.0     # thickness (Z)

    cut_size = 16.0   # square cutout size
    cut_depth = 3.0   # depth of cut (negative extrude into plate)
    cut_fillet = 3.0  # corner radius of the square cutout

    # Keep cutouts safely inside the plate
    margin = 2.0
    cut_size = min(cut_size, plate_W - 2 * margin, plate_L - 2 * margin)
    cut_fillet = min(cut_fillet, cut_size / 2 - 0.01)

    # --- Base plate: sketch long rectangle then extrude ---
    plate = (
        cq.Workplane("XY")
        .rect(plate_L, plate_W)
        .extrude(plate_T)
    )

    # --- Two rounded-square cutouts at two corners along the long edge ---
    # Place them at the two corners on the +Y long edge: (±L/2, +W/2)
    # Use a Sketch to make rounded squares, then cut (negative extrude).
    cut_sk = (
        cq.Sketch()
        .rect(cut_size, cut_size)
        .vertices()
        .fillet(cut_fillet)
    )

    cutouts = (
        plate
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([
            ( plate_L/2 - cut_size/2 - margin,  plate_W/2 - cut_size/2 - margin),
            (-plate_L/2 + cut_size/2 + margin,  plate_W/2 - cut_size/2 - margin),
        ])
        .placeSketch(cut_sk)
        .cutBlind(-cut_depth)
    )

    final_result = cutouts
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998088/gpt_generated.stl")