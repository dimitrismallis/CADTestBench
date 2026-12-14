
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    main_d = 1.5
    main_r = main_d / 2.0
    height = 0.1

    hole_d = 0.1124
    hole_r = hole_d / 2.0

    padding = 0.041187

    # Offset from center for square hole pattern
    offset = (main_r / 2.0) - hole_r - padding

    # Hole centers in a square layout (before 45° rotation)
    pts = [
        ( offset,  offset),
        ( offset, -offset),
        (-offset,  offset),
        (-offset, -offset),
    ]

    # --- Model ---
    part = (
        cq.Workplane("XY")
        .circle(main_r)
        .extrude(height)
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(pts)
        .hole(hole_d)  # through hole (default depth=None => thru all)
    )

    # Rotate hole square pattern diagonally relative to cylinder (about Z)
    part = part.rotate((0, 0, 0), (0, 0, 1), 45)

    # Rotate entire part 90 degrees about Y
    part = part.rotate((0, 0, 0), (0, 1, 0), 90)

    # Center the part in 3D space (move bounding-box center to origin)
    bb = part.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    part = part.translate((-cx, -cy, -cz))

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00034243/gpt_generated.stl")