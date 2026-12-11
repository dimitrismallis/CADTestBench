import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    base_len = 0.830095
    base_wid = 0.830095
    base_h = 0.1703531

    inner_len = 0.676879
    inner_wid = 0.676879
    inner_depth = 0.105467

    center_cyl_d = 0.327945
    center_cyl_h = 0.105467

    corner_cyl_d = 0.25606
    corner_cyl_h = 0.094448

    # Main square base
    result = cq.Workplane("XY").box(base_len, base_wid, base_h)

    # Hollow out inside with a centered smaller square (not through) on top face
    result = (
        result.faces(">Z")
        .workplane(centerOption="CenterOfBoundBox")
        .rect(inner_len, inner_wid)
        .cutBlind(-inner_depth)
    )

    # Add a single circular feature centered on the bottom face
    result = (
        result.faces("<Z")
        .workplane(centerOption="CenterOfBoundBox")
        .circle(center_cyl_d / 2)
        .extrude(center_cyl_h)
    )

    # Four corner cylinders on top
    # Calculate offset from center to place circles near corners
    offset_x = (base_len / 2) - (corner_cyl_d / 2) - 0.02 * base_len  # 2% margin from edge
    offset_y = (base_wid / 2) - (corner_cyl_d / 2) - 0.02 * base_wid

    corner_points = [
        ( offset_x,  offset_y),
        (-offset_x,  offset_y),
        (-offset_x, -offset_y),
        ( offset_x, -offset_y),
    ]

    result = (
        result.faces(">Z")
        .workplane(centerOption="CenterOfBoundBox")
        .pushPoints(corner_points)
        .circle(corner_cyl_d / 2)
        .extrude(corner_cyl_h)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00852000/gpt_generated.stl')