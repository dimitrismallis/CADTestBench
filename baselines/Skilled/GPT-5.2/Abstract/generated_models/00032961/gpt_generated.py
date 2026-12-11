
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 120.0          # overall length of the brace
    width = 30.0            # overall width (also sets end radius)
    thickness = 4.0         # plate thickness

    hole_d = 6.0            # hole diameter
    hole_inset = 12.0       # distance from each end to hole center (along length)

    r = width / 2.0
    straight_len = length - 2.0 * r
    if straight_len <= 0:
        raise ValueError("length must be > width to form a capsule (semi-circular ends).")

    # --- Base: capsule (long rectangle with semi-circular ends) ---
    base = (
        cq.Workplane("XY")
        .slot2D(straight_len, width)   # creates a capsule profile centered at origin
        .extrude(thickness)
    )

    # --- Holes near the centers of the semi-circular ends ---
    # End centers are at x = +/- straight_len/2
    x_end = straight_len / 2.0
    holes = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(x_end - hole_inset, 0.0), (-x_end + hole_inset, 0.0)])
        .hole(hole_d)
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00032961/gpt_generated.stl")