
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 1.23418
    W = 0.617188
    H = 0.75

    cyl_h = 0.140625
    cyl_d = 0.380469
    cyl_r = cyl_d / 2.0

    pad_from_length_edges = 0.118359  # padding from the +/-X edges of the prism

    # Cylinder centers along X, symmetric about origin:
    # distance from each end to cylinder center = pad + radius
    x_center = (L / 2.0) - pad_from_length_edges - cyl_r

    # --- Base brick (centered on origin) ---
    brick = cq.Workplane("XY").box(L, W, H, centered=True)

    # --- Two bottom cylinders (stud-tubes), attached to the underside ---
    # Place cylinder centers on the bottom face plane (z = -H/2), then extrude downward.
    tubes = (
        cq.Workplane("XY", origin=(0, 0, -H / 2.0))
        .pushPoints([(-x_center, 0.0), (x_center, 0.0)])
        .circle(cyl_r)
        .extrude(-cyl_h)  # downward from the bottom face
    )

    final_result = brick.union(tubes)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520321/gpt_generated.stl")