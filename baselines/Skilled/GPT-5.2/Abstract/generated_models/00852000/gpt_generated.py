
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    sq_size = 60.0          # square side length
    sq_h = 8.0              # square extrusion height ("slightly extrude")
    wall = 2.5              # wall thickness for hollowing (top remains)

    # Center boss (on bottom, centered)
    boss_r = 7.0
    boss_h = sq_h - 1.0     # slightly less than square height

    # Four top bosses near corners
    corner_r = 6.0          # slightly smaller than first circle
    corner_h = sq_h - 1.5   # slightly less extruded than the square

    # Corner boss placement (near corners but with margin)
    margin = 10.0
    corner_xy = (sq_size / 2.0 - margin)

    # --- Base: square extruded ---
    base = cq.Workplane("XY").rect(sq_size, sq_size).extrude(sq_h)

    # --- Hollow out inside WITHOUT removing the top (closed cavity) ---
    # Cut an inner box from the bottom, leaving walls and a top "ceiling"
    inner_cut = (
        cq.Workplane("XY")
        .rect(sq_size - 2 * wall, sq_size - 2 * wall)
        .extrude(sq_h - wall)  # leaves top thickness = wall
        .translate((0, 0, wall))  # leaves bottom thickness = wall
    )
    base = base.cut(inner_cut)

    # --- Bottom-centered small circle extruded slightly less than square ---
    base = (
        base
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .circle(boss_r)
        .extrude(boss_h, combine=True)
    )

    # --- Four circles on top near corners, symmetric ---
    pts = [
        ( corner_xy,  corner_xy),
        (-corner_xy,  corner_xy),
        (-corner_xy, -corner_xy),
        ( corner_xy, -corner_xy),
    ]

    base = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(pts)
        .circle(corner_r)
        .extrude(corner_h, combine=True)
    )

    final_result = base
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00852000/gpt_generated.stl")