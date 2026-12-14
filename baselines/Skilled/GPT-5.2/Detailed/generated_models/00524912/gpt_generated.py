
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    # Larger "door" plate (in XY, extruded +Z)
    L1 = 0.416808
    W1 = 0.033235
    H1 = 0.75

    # Smaller "hinge" plate (intended in YZ, extruded +X)
    L2 = 0.211685
    W2 = 0.065736
    H2 = 0.411987

    pad = 0.0065309  # padding from the base (bottom) of the larger rectangle

    # --- Build larger rectangle in XY plane, extruded in +Z ---
    # Use centered=(True,True,False) so bottom sits on Z=0 (base reference for padding)
    door = cq.Workplane("XY").box(L1, W1, H1, centered=(True, True, False))

    # --- Build smaller rectangle in YZ plane, extruded in +X ---
    # In the YZ plane, the 2D profile axes are: X->Y, Y->Z.
    # So use rect(W2, L2) to map:
    #   - width along Y  = W2
    #   - length along Z = L2
    # Extrude along +X by H2.
    hinge = (
        cq.Workplane("YZ")
        .rect(W2, L2)
        .extrude(H2, combine=False)
    )

    # --- Positioning ---
    # Requirements interpreted:
    # - "centered at the same point as the larger rectangle" -> align hinge profile center to door center in Y and Z.
    # - "translated such that it is connected at one edge to the larger rectangle"
    #   Connect hinge's -X face to door's +X side face (door extends from -L1/2 to +L1/2 in X).
    # - "padding of 0.0065309 units from the base of the larger rectangle"
    #   Base is Z=0; place hinge so its bottom is at Z=pad.
    #
    # Hinge extents:
    #   X: [0, H2] because extrude from YZ plane at X=0 in +X
    #   Y: [-W2/2, +W2/2]
    #   Z: [-L2/2, +L2/2] because rect is centered on YZ origin
    #
    # To connect at one edge: set hinge's X=0 plane to door's X=+L1/2 plane -> translate +X by L1/2.
    # To satisfy padding from base: hinge bottom Z = -L2/2 + zShift = pad -> zShift = pad + L2/2
    x_shift = L1 / 2.0
    z_shift = pad + L2 / 2.0

    hinge = hinge.translate((x_shift, 0.0, z_shift))

    # --- Combine ---
    final_result = door.union(hinge)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00524912/gpt_generated.stl")