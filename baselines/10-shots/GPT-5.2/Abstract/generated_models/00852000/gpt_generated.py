
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    sq_size = 60.0
    sq_height = 8.0

    wall_thickness = 2.5  # hollowing thickness; keeps the top (closed shell)

    # Bottom center boss (small circle)
    boss_d = 14.0
    boss_h = sq_height - 1.0  # slightly less than the square height

    # Four top corner bosses (slightly smaller)
    corner_d = 11.0
    corner_h = sq_height - 1.5  # slightly less than the square height

    # Corner boss placement (near corners, but inset a bit)
    inset = 10.0
    corner_xy = (sq_size / 2.0 - inset)

    # --- Base: square, slightly extruded ---
    base = cq.Workplane("XY").rect(sq_size, sq_size).extrude(sq_height)

    # --- Hollow out inside WITHOUT removing the top (closed shell) ---
    # shell() hollows the solid; selecting the bottom face and using a negative thickness
    # creates an internal cavity while keeping the top intact.
    hollow = base.faces("<Z").shell(-wall_thickness)

    # --- Bottom-centered small circle, extruded slightly less than the square ---
    bottom_boss = (
        cq.Workplane("XY")
        .circle(boss_d / 2.0)
        .extrude(boss_h)
    )

    # --- Four top circles near corners, symmetric, slightly less extruded than the square ---
    top_bosses = (
        cq.Workplane("XY")
        .workplane(offset=sq_height)  # start on top surface
        .pushPoints([
            ( corner_xy,  corner_xy),
            (-corner_xy,  corner_xy),
            (-corner_xy, -corner_xy),
            ( corner_xy, -corner_xy),
        ])
        .circle(corner_d / 2.0)
        .extrude(corner_h)
    )

    final_result = hollow.union(bottom_boss).union(top_bosses)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00852000/gpt_generated.stl")