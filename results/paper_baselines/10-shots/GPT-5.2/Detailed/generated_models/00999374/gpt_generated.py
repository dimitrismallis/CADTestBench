
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters from prompt ---
    pts = [
        (-0.215997, -0.071707),
        (0.283196/2 - 0.086266, -0.571139/2 + 0.128415),
        (0.283196/2 + 0.154673, 0.571139/2 - 0.103869),
        (0.283196/3 - 0.094331, 0.571139 - 0.45031),
    ]
    body_h = 0.493701

    prism_x = 0.1323
    prism_y = 0.78659
    prism_z = 0.203642
    rot_z_deg = -41.7
    prism_pos = (0.223543, -0.361526, 0.301748)

    # --- Main excavator body: irregular rhombus extruded ---
    body = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(body_h)
    )

    # --- Attachment: rectangular prism, rotated about Z then translated ---
    prism = (
        cq.Workplane("XY")
        .box(prism_x, prism_y, prism_z)  # centered at origin
        .rotate((0, 0, 0), (0, 0, 1), rot_z_deg)
        .translate(prism_pos)
    )

    # --- Combine to form final model ---
    final_result = body.union(prism)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00999374/gpt_generated.stl")