
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (mm)
    # Larger "door" plate in XY
    L1 = 100.0   # length in X
    W1 = 60.0    # width in Y
    T1 = 4.0     # extrusion in +Z

    # Smaller "hinge" plate in YZ (about half length/width, almost 2x thickness)
    L2 = L1 * 0.5   # length in Y
    W2 = W1 * 0.5   # width in Z
    T2 = T1 * 1.9   # extrusion in +X (almost twice T1)

    # Build larger rectangle on XY, centered at origin, extruded in +Z
    door = (
        cq.Workplane("XY")
        .rect(L1, W1)
        .extrude(T1)
    )

    # Build smaller rectangle on YZ, centered at origin, extruded in +X
    hinge = (
        cq.Workplane("YZ")
        .rect(L2, W2)
        .extrude(T2)
    )

    # Connect at one edge:
    # - Door spans X: [-L1/2, +L1/2]
    # - Hinge spans X: [0, +T2] when extruded from YZ plane
    # Move hinge so its left face sits on the door's +X edge (x = +L1/2)
    hinge = hinge.translate((L1 / 2.0, 0.0, 0.0))

    final_result = door.union(hinge)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00524912/gpt_generated.stl")