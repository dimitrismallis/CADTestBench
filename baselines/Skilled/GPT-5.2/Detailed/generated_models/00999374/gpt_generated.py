
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    pts = [
        (-0.215997, -0.071707),
        (0.283196 / 2 - 0.086266, -0.571139 / 2 + 0.128415),
        (0.283196 / 2 + 0.154673, 0.571139 / 2 - 0.103869),
        (0.283196 / 3 - 0.094331, 0.571139 - 0.45031),
    ]
    body_h = 0.493701

    prism_x = 0.1323
    prism_y = 0.78659
    prism_z = 0.203642
    prism_rot_z_deg = -41.7
    prism_pos = (0.223543, -0.361526, 0.301748)

    # --- Main body: irregular rhombus sketch -> extrude ---
    body = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(body_h)
    )

    # --- Rectangular prism (arm/attachment) ---
    # Create centered box, rotate about Z through origin, then translate to target position.
    prism = (
        cq.Workplane("XY")
        .box(prism_x, prism_y, prism_z, centered=True)
        .rotate((0, 0, 0), (0, 0, 1), prism_rot_z_deg)
        .translate(prism_pos)
    )

    # --- Attach prism to the body ---
    # Union will "attach" wherever they intersect/touch. The provided translation is used as-is.
    final_result = body.union(prism)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00999374/gpt_generated.stl")