
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters for the main (large) cylinder ---
    D1 = 80.0   # diameter
    H1 = 120.0  # height (long)

    # --- Derived parameters per prompt ---
    # Second cylinder: 1/8 height and 1/4 diameter of the first
    D2 = D1 / 4.0
    H2 = H1 / 8.0

    # Third cylinder: twice the height and 1/2 the diameter of the second
    D3 = D2 / 2.0
    H3 = H2 * 2.0

    # Placement: second cylinder protrudes from one circular base of the first
    # and is slightly below the center (offset in -Y direction).
    offset_y = -D1 * 0.15  # "slightly below center" (tweak as desired)

    # Main cylinder centered on origin, axis along Z
    main_cyl = cq.Workplane("XY").circle(D1 / 2.0).extrude(H1)

    # Build the second cylinder on the top face (>Z) of the main cylinder
    # and extrude outward (+Z) from that face.
    second_cyl = (
        main_cyl
        .faces(">Z").workplane()
        .center(0, offset_y)
        .circle(D2 / 2.0)
        .extrude(H2)
    )

    # Third cylinder: concentric with the second, protruding outward from the second
    third_cyl = (
        second_cyl
        .faces(">Z").workplane()
        .center(0, offset_y)
        .circle(D3 / 2.0)
        .extrude(H3)
    )

    final_result = third_cyl
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670268/gpt_generated.stl")