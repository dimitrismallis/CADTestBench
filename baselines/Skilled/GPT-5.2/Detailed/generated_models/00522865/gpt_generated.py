
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    base_L = 1.5
    base_W = 1.2
    base_H = 0.147638

    pocket_L = 0.975
    pocket_W = 0.675
    pocket_D = 0.11811

    top2_L = 1.25274
    top2_W = 0.982742
    top2_H = 0.041339

    boss_L = 0.059055
    boss_W = 0.11811
    boss_H = 0.088583

    # Offsets from edges of the 2nd rectangle to the boss footprint
    off_from_end = 0.390573   # from +/-X end
    off_from_side = 0.314204  # from +/-Y side

    # Compute boss center location in the 2nd-rectangle local coordinates
    boss_cx = (top2_L / 2.0) - off_from_end - (boss_L / 2.0)
    boss_cy = (top2_W / 2.0) - off_from_side - (boss_W / 2.0)

    # --- Build base ---
    base = cq.Workplane("XY").box(base_L, base_W, base_H, centered=True)

    # Center pocket cut from the top face
    base = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(pocket_L, pocket_W)
        .cutBlind(-pocket_D)
    )

    # --- Add 2nd rectangle on top of base (centered) ---
    base = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(top2_L, top2_W)
        .extrude(top2_H)
    )

    # --- Add 3rd rectangles (two bosses), mirrored across Y (opposite side) ---
    # Place on top of the 2nd rectangle
    bosses = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(boss_cx, boss_cy), (boss_cx, -boss_cy)])
        .rect(boss_L, boss_W)
        .extrude(boss_H)
    )

    result = bosses

    # --- Translate so the base is centered vertically at its half height ---
    # With centered=True, the base already spans [-base_H/2, +base_H/2] in Z.
    # To make the base centered at z=base_H/2, shift up by base_H/2.
    result = result.translate((0, 0, base_H / 2.0))

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00522865/gpt_generated.stl")