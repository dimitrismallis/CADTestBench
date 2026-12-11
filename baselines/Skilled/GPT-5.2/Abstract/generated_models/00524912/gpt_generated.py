
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Larger "door" plate (lies in XY, extrudes +Z)
    L = 100.0   # length in X
    W = 60.0    # width in Y
    t1 = 8.0    # extrusion thickness in Z

    # Smaller "hinge" plate (lies in YZ, extrudes +X)
    L2 = L * 0.5   # length in Y (half of W would also be reasonable; prompt says half length/width)
    W2 = W * 0.5   # width in Z
    t2 = t1 * 1.9  # almost twice as much as t1

    # --- Build larger rectangle in XY plane ---
    door = cq.Workplane("XY").rect(L, W).extrude(t1)

    # --- Build smaller rectangle in YZ plane, centered at same point, connected along one edge ---
    # Create on YZ plane (x=0), then extrude in +X.
    # To "connect at one edge" with the door, place the hinge so its Z-min edge sits on the door's top face (z = t1).
    hinge = (
        cq.Workplane("YZ", origin=(0, 0, 0))
        .center(0, t1 + W2 / 2.0)   # shift in (Y,Z) so bottom edge is at z=t1
        .rect(L2, W2)               # on YZ: width along Y, height along Z
        .extrude(t2)                # extrude along +X
    )

    final_result = door.union(hinge)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00524912/gpt_generated.stl")