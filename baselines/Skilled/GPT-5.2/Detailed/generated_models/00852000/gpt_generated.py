
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    outer_xy = 0.830095
    outer_h  = 0.1703531

    pocket_xy = 0.676879
    pocket_d  = 0.105467  # depth from top, leaving the top intact (i.e., not thru)

    center_boss_d = 0.327945
    center_boss_h = 0.105467

    corner_boss_d = 0.25606
    corner_boss_h = 0.094448

    # Place corner bosses "near a corner" on the top face.
    # Use a small margin from the outer edges.
    margin = 0.08
    corner_offset = outer_xy / 2.0 - margin

    # --- Base solid ---
    base = cq.Workplane("XY").box(outer_xy, outer_xy, outer_h, centered=(True, True, False))

    # --- Hollow pocket from the top (does not remove the top face; just a blind cut) ---
    base = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(pocket_xy, pocket_xy)
        .cutBlind(-pocket_d)
    )

    # --- Center cylinder on the bottom, extruded upward ---
    base = (
        base
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .circle(center_boss_d / 2.0)
        .extrude(center_boss_h, combine=True)
    )

    # --- Four corner cylinders on the top face ---
    corner_pts = [
        ( corner_offset,  corner_offset),
        (-corner_offset,  corner_offset),
        (-corner_offset, -corner_offset),
        ( corner_offset, -corner_offset),
    ]

    base = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(corner_pts)
        .circle(corner_boss_d / 2.0)
        .extrude(corner_boss_h, combine=True)
    )

    final_result = base
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00852000/gpt_generated.stl")