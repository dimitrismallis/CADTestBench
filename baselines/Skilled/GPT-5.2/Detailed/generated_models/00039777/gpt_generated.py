
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    H = 0.103604
    L = 0.725228

    y_mid = L / 2.0
    y_q = L / 4.0 + 0.0155

    # Vertex coordinates (closed profile will be created automatically)
    pts = [
        (0.0, 0.0),
        (L, 0.0),
        (0.932436, y_q),
        (1.05676, y_mid),
        (0.932436, L - y_q),
        (L, L),
        (0.0, L),
    ]

    # Build 2D profile and extrude
    solid = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(H)
    )

    # Translate and rotate for "proper orientation".
    # Since the prompt doesn't specify exact target axes, we:
    # 1) move the solid so its bounding-box center is at the origin
    # 2) rotate so the extrusion direction becomes +Y (common re-orientation)
    bb = solid.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0

    final_result = (
        solid
        .translate((-cx, -cy, -cz))
        .rotate((0, 0, 0), (1, 0, 0), -90)  # Z-up extrusion -> Y-up
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00039777/gpt_generated.stl")