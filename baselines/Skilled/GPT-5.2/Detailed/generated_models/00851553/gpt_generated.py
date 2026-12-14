
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 1.05974
    W = 0.362338
    top_thk = W  # extrude depth for upper part

    inner_L = 0.954546
    inner_W = 0.261039
    pocket_depth = 0.314632

    leg_L = 0.041039   # along X
    leg_W = 0.136796   # along Y
    leg_H = 0.314632   # along Z (downwards from underside)

    rod_d = 0.108522
    rod_r = rod_d / 2.0

    # --- Upper workbench body (hollowed) ---
    top = cq.Workplane("XY").rect(L, W).extrude(top_thk)

    # Cut a centered pocket from the top face downward
    top = (
        top.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(inner_L, inner_W)
        .cutBlind(pocket_depth)
    )

    # --- Legs (two rectangular prisms) attached to underside ---
    # Place legs near left/right ends, centered in Y, on the bottom face
    x_leg = (L / 2.0) - (leg_L / 2.0)
    leg_pts = [(-x_leg, 0.0), (x_leg, 0.0)]

    legs = (
        top.faces("<Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints(leg_pts)
        .rect(leg_L, leg_W)
        .extrude(-leg_H)  # extrude downward from underside
    )

    # --- Connecting rod between legs near their bottom ends ---
    # Rod axis along X, located at the mid-height of the legs (near bottom end)
    # Use a workplane on YZ at the rod center, then extrude along X.
    z_bottom_of_top = -top_thk
    z_leg_bottom = z_bottom_of_top - leg_H
    z_rod = z_leg_bottom + rod_r * 1.2  # slightly above absolute bottom, "near bottom ends"

    # Distance between inner faces of legs along X:
    # leg centers at +/- x_leg, each has half-length leg_L/2
    rod_len = (2.0 * x_leg) - leg_L
    if rod_len <= 0:
        rod_len = 0.001  # safety

    rod = (
        cq.Workplane("YZ", origin=(0, 0, z_rod))
        .circle(rod_r)
        .extrude(rod_len, both=True)  # centered about X=0, spans between legs
    )

    final_result = legs.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00851553/gpt_generated.stl")