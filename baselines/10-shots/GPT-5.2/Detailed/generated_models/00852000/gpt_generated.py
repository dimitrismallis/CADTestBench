
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    base_xy = 0.830095
    base_h = 0.1703531

    pocket_xy = 0.676879
    pocket_depth = 0.105467  # cut down from top, leaving the top surface intact around the pocket

    center_cyl_d = 0.327945
    center_cyl_h = 0.105467  # extruded from bottom upward

    corner_cyl_d = 0.25606
    corner_cyl_h = 0.094448  # extruded from top upward

    # Corner circle placement (near corners, symmetric)
    # Use a small margin from outer edges; centers at +/- (base/2 - margin)
    margin = 0.12
    corner_offset = base_xy / 2.0 - margin

    # Base solid
    result = cq.Workplane("XY").box(base_xy, base_xy, base_h, centered=(True, True, False))

    # Top pocket (hollow inside without removing top face entirely)
    result = (
        result
        .faces(">Z").workplane()
        .rect(pocket_xy, pocket_xy)
        .cutBlind(-pocket_depth)
    )

    # Center cylinder on bottom, extruded upward
    result = (
        result
        .faces("<Z").workplane()
        .circle(center_cyl_d / 2.0)
        .extrude(center_cyl_h)
    )

    # Four corner cylinders on top, extruded upward
    pts = [
        ( corner_offset,  corner_offset),
        ( corner_offset, -corner_offset),
        (-corner_offset,  corner_offset),
        (-corner_offset, -corner_offset),
    ]
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(pts)
        .circle(corner_cyl_d / 2.0)
        .extrude(corner_cyl_h)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00852000/gpt_generated.stl")