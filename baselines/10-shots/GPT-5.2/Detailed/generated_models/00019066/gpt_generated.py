
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle parameters
    rect_len = 0.345      # along X
    rect_wid = 0.0024     # along Y
    rect_thk = 0.0024     # small extrusion thickness along Z (not specified; chosen to be marginal)

    # Small rod parameters (rectangular prism) - pointing up (+Z)
    rod_x = 0.00375
    rod_y = 0.75
    rod_h = 0.0075

    # Base plate: centered at origin
    base = cq.Workplane("XY").box(rect_len, rect_wid, rect_thk, centered=True)

    # Place rod at one top corner of the base.
    # Use the top face workplane, then position to +X/+Y corner.
    # Make rod sit on the top face: centered in Z by default, so raise by rod_h/2.
    rod = (
        base.faces(">Z").workplane()
        .center(rect_len / 2 - rod_x / 2, rect_wid / 2 - rod_y / 2)
        .box(rod_x, rod_y, rod_h, centered=True)
        .translate((0, 0, rod_h / 2))  # ensure it sits on the top face
    )

    final_result = base.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00019066/gpt_generated.stl")