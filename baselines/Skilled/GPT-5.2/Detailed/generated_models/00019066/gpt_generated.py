
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    rect_len = 0.345     # along X
    rect_wid = 0.0024    # along Y
    rect_thk = 0.0024    # small "marginal" extrusion thickness along Z (not specified; chosen small)

    rod_x = 0.00375      # along X
    rod_y = 0.75         # along Y
    rod_z = 0.0075       # along Z (upwards)

    # --- Base: thin extruded rectangle on XY, +Z up ---
    base = cq.Workplane("XY").box(rect_len, rect_wid, rect_thk, centered=True)

    # --- Rod: placed at one top corner of the base, pointing up (+Z) ---
    # Choose the (+X, +Y) corner of the base top face.
    # Place rod so its bottom sits on the base top surface and its inner corner aligns to the base corner.
    x_corner = rect_len / 2.0
    y_corner = rect_wid / 2.0
    z_top = rect_thk / 2.0

    rod_center = (
        x_corner + rod_x / 2.0,
        y_corner + rod_y / 2.0,
        z_top + rod_z / 2.0
    )

    rod = cq.Workplane("XY").box(rod_x, rod_y, rod_z, centered=True).translate(rod_center)

    final_result = base.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00019066/gpt_generated.stl")