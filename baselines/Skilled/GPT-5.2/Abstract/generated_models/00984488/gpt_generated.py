
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    square_size = 40.0   # side length of the square (mm)
    semi_r = square_size / 2.0  # semicircle radius so it matches the square width
    thickness = 10.0     # extrusion height (mm)

    # --- Build 2D profile: square + top-attached semicircle ---
    # Square centered at origin: spans x=[-s/2, s/2], y=[-s/2, s/2]
    # Semicircle sits on top edge y=+s/2, with its diameter along that edge.
    profile = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .moveTo(-semi_r, square_size / 2.0)                 # left end of diameter on top edge
        .threePointArc((0.0, square_size / 2.0 + semi_r),   # arc peak
                       (semi_r, square_size / 2.0))         # right end of diameter
        .close()
    )

    # --- Extrude the combined sketch ---
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00984488/gpt_generated.stl")