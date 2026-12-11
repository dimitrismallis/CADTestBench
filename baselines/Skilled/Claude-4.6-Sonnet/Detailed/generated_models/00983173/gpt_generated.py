
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters (all in inches) ---
    sq_side      = 1.3125
    sq_height    = 0.0625
    hole_dia     = 0.05
    hole_radius  = hole_dia / 2
    corner_offset = 0.1      # distance from edge to hole center

    cyl_outer_dia = 1.0
    cyl_inner_dia = 0.9375
    cyl_height    = 0.6875

    z_translate   = 0.03125

    # --- Square plate ---
    plate = (
        cq.Workplane("XY")
        .rect(sq_side, sq_side)
        .extrude(sq_height)
    )

    # --- Four corner holes ---
    # Corner hole centers offset inward from each corner
    half = sq_side / 2 - corner_offset
    hole_positions = [
        ( half,  half),
        (-half,  half),
        (-half, -half),
        ( half, -half),
    ]

    plate = (
        plate
        .faces(">Z")
        .workplane()
        .pushPoints(hole_positions)
        .circle(hole_radius)
        .cutThruAll()
    )

    # --- Hollow cylinder ---
    # Centered on the plate (XY origin), starting below the plate so it
    # intersects the plate and extends through it.
    # The cylinder is centered at z = cyl_height/2 - some offset so it
    # passes through the plate. We place it centered at z=0 of the plate
    # workplane and extrude upward; to make it intersect we start it at
    # -(cyl_height - sq_height)/2 so it is centered on the plate mid-plane.

    cyl_z_start = -(cyl_height - sq_height) / 2  # center cylinder on plate

    hollow_cyl = (
        cq.Workplane("XY")
        .workplane(offset=cyl_z_start)
        .circle(cyl_outer_dia / 2)
        .circle(cyl_inner_dia / 2)
        .extrude(cyl_height)
    )

    # --- Combine plate and hollow cylinder ---
    assembly = plate.union(hollow_cyl)

    # --- Translate the entire assembly in Z ---
    assembly = assembly.translate((0, 0, z_translate))

    final_result = assembly
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00983173/gpt_generated.stl")