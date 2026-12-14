
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bottom_width = 60.0   # longer base of trapezium
    top_width    = 30.0   # shorter base (centered)
    height       = 25.0   # distance between the parallel sides
    prism_length = 40.0   # extrusion distance (+Z)

    # Regular/isosceles trapezium: top base centered over bottom base
    dx = (bottom_width - top_width) / 2.0

    # 2D vertices in XY plane (counter-clockwise)
    pts = [
        (-bottom_width/2.0, 0.0),
        ( bottom_width/2.0, 0.0),
        ( top_width/2.0,    height),
        (-top_width/2.0,    height),
    ]

    # Build sketch (wire) then extrude into a prism
    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_length)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00985494/gpt_generated.stl")