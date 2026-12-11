
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units are mm by default in CadQuery; using given "units" as-is) ---
    base_len = 0.3
    top_len = 0.225
    trap_h = 0.1875
    extrude_len = 0.75

    # Half-dimensions for a centered isosceles trapezium
    b2 = base_len / 2.0
    t2 = top_len / 2.0
    h2 = trap_h / 2.0

    # Trapezium vertices (counter-clockwise), centered at origin on XY plane:
    # bottom edge at y = -h/2, top edge at y = +h/2
    pts = [
        (-b2, -h2),
        ( b2, -h2),
        ( t2,  h2),
        (-t2,  h2),
    ]

    # Create the 2D profile and extrude along +Z
    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_len)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998283/gpt_generated.stl")