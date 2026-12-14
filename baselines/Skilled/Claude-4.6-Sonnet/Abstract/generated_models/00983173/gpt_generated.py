
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    sq_size    = 60.0   # square side length
    sq_thick   = 4.0    # square plate thickness
    hole_d     = 4.0    # corner hole diameter
    margin     = 8.0    # corner hole inset from edge

    cyl_outer  = 20.0   # hollow cylinder outer diameter
    cyl_inner  = 14.0   # hollow cylinder inner diameter
    cyl_height = 30.0   # total height of hollow cylinder

    # --- Square plate ---
    plate = (
        cq.Workplane("XY")
        .rect(sq_size, sq_size)
        .extrude(sq_thick)
    )

    # --- Four corner holes through the plate ---
    plate = (
        plate
        .faces(">Z").workplane()
        .rect(sq_size - 2 * margin, sq_size - 2 * margin, forConstruction=True)
        .vertices()
        .hole(hole_d)
    )

    # --- Hollow cylinder centered on the plate, extending through it ---
    # The cylinder is centered at (0, 0) and spans from below the plate to above it
    # so it fully intersects / passes through the plate.
    cyl_z_start = sq_thick / 2.0 - cyl_height / 2.0   # center cylinder on plate mid-height

    hollow_cyl = (
        cq.Workplane(cq.Plane(origin=(0, 0, cyl_z_start), normal=(0, 0, 1)))
        .circle(cyl_outer / 2.0)
        .circle(cyl_inner / 2.0)
        .extrude(cyl_height)
    )

    # --- Union plate and hollow cylinder ---
    final_result = plate.union(hollow_cyl)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00983173/gpt_generated.stl")