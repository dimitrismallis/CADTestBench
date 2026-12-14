
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    top_L = 1.05974
    top_W = 0.362338
    top_H = top_W  # extrude depth/height

    inner_L = 0.954546
    inner_W = 0.261039
    pocket_depth = 0.314632  # cut depth from top face downward

    leg_L = 0.041039   # along X
    leg_W = 0.136796   # along Y
    leg_H = 0.314632   # along Z (downward from underside)

    rod_D = 0.108522

    # --- Top (hollowed) ---
    top = (
        cq.Workplane("XY")
        .rect(top_L, top_W)
        .extrude(top_H)  # base at Z=0, top at Z=top_H
    )

    # Hollow pocket cut from the top face
    top = (
        top.faces(">Z").workplane()
        .rect(inner_L, inner_W)
        .cutBlind(-pocket_depth)
    )

    # --- Legs (two) ---
    # Place legs under the top, centered in Y, near left/right ends in X.
    # Leg center x-positions so the leg outer faces are approximately flush with the top ends:
    x_left = -top_L / 2 + leg_L / 2
    x_right = top_L / 2 - leg_L / 2
    z_leg_center = (top_H - leg_H / 2)  # leg extends down from underside at Z=0 to Z=-leg_H

    left_leg = (
        cq.Workplane("XY")
        .center(x_left, 0)
        .rect(leg_L, leg_W)
        .extrude(leg_H, dir=(0, 0, -1))
    )

    right_leg = (
        cq.Workplane("XY")
        .center(x_right, 0)
        .rect(leg_L, leg_W)
        .extrude(leg_H, dir=(0, 0, -1))
    )

    # --- Rod connecting legs near their bottom ends ---
    # Run along X between the inner faces of legs, centered in Y, and near the bottom in Z.
    inner_face_left = x_left + leg_L / 2
    inner_face_right = x_right - leg_L / 2
    rod_len = max(0.0, inner_face_right - inner_face_left)

    # Position rod a bit above the very bottom: center at (-leg_H + rod_D) from Z=0 plane
    rod_center_z = -leg_H + rod_D  # near bottom ends
    rod_center_x = (inner_face_left + inner_face_right) / 2

    rod = (
        cq.Workplane("YZ")  # in this plane, X is normal; extrude along X
        .center(0, rod_center_z)  # (Y, Z) in YZ plane
        .circle(rod_D / 2)
        .extrude(rod_len)
        .translate((rod_center_x - rod_len / 2, 0, 0))
    )

    final_result = top.union(left_leg).union(right_leg).union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00851553/gpt_generated.stl")