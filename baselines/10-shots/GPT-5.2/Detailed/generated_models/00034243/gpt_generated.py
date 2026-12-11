
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    main_d = 1.5
    main_r = main_d / 2.0
    height = 0.1

    hole_d = 0.1124
    hole_r = hole_d / 2.0
    padding = 0.041187

    # Offset of each hole center from origin along X and Y (square layout)
    offset = (main_r / 2.0) - (hole_d / 2.0) - padding

    # Main cylinder
    part = cq.Workplane("XY").circle(main_r).extrude(height)

    # Create four through-holes on a square, then rotate the hole pattern by 45 degrees
    holes = (
        cq.Workplane("XY")
        .pushPoints([
            ( offset,  offset),
            ( offset, -offset),
            (-offset,  offset),
            (-offset, -offset),
        ])
        .circle(hole_r)
        .extrude(height * 2.0, both=True)  # ensure through-cut
        .rotate((0, 0, 0), (0, 0, 1), 45)  # diagonal (square rotated in-plane)
    )

    part = part.cut(holes)

    # Rotate 90 degrees about Y-axis
    part = part.rotate((0, 0, 0), (0, 1, 0), 90)

    # Center the final solid at the origin
    bb = part.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    part = part.translate((-cx, -cy, -cz))

    return part

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00034243/gpt_generated.stl")