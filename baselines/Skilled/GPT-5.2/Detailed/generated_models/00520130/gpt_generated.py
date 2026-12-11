
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 1.05   # main length (X)
    W = 0.375  # main width  (Y)
    H = 0.9    # height (Z)

    l2 = 0.6   # side rectangle length (X)
    w2 = 0.15  # side rectangle width  (Y)

    # --- Main block (centered on origin, extruded +Z) ---
    main = cq.Workplane("XY").rect(L, W).extrude(H)

    # --- Side protrusions: attach to left and right faces and extrude outward ---
    # Left face is at X = -L/2, outward direction is -X
    left_boss = (
        main
        .faces("<X").workplane(centerOption="CenterOfMass")
        .rect(l2, w2)
        .extrude(H, combine=True)  # extrudes outward from the face (toward -X)
    )

    # Right face is at X = +L/2, outward direction is +X
    both_bosses = (
        left_boss
        .faces(">X").workplane(centerOption="CenterOfMass")
        .rect(l2, w2)
        .extrude(H, combine=True)  # extrudes outward from the face (toward +X)
    )

    final_result = both_bosses
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520130/gpt_generated.stl")