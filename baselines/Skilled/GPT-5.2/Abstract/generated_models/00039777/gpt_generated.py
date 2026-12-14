
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Base "pentagon-like" outline (symmetric about Y axis)
    w = 60.0          # overall width
    h = 40.0          # overall height
    top_y = h / 2.0
    bot_y = -h / 2.0

    # Create a "roof" top with two top edges, each split into two nearly-collinear segments.
    # The obtuse angle is controlled by a tiny "kink" offset (kink_dy).
    top_flat = 18.0   # small top flat width
    shoulder_y = 6.0  # how far down the shoulders are from the top
    kink_dx = 10.0    # horizontal distance from shoulder to kink point
    kink_dy = 0.35    # small vertical offset to make the angle slightly < 180° (obtuse, near straight)

    # Bottom width (wider than top)
    bottom_w = w
    shoulder_w = 0.78 * w  # width at shoulder level

    # Extrusion
    thickness = 12.0

    # --- Derived points (clockwise) ---
    # Bottom corners
    p0 = (-bottom_w / 2.0, bot_y)
    p1 = ( bottom_w / 2.0, bot_y)

    # Right shoulder
    p2 = ( shoulder_w / 2.0, top_y - shoulder_y)

    # Right top edge split into two segments with a tiny kink (obtuse angle near 180)
    # Segment 1: shoulder -> kink, Segment 2: kink -> top-right of flat
    p3 = ( (shoulder_w / 2.0) - kink_dx, (top_y - shoulder_y) + (shoulder_y * 0.65) + kink_dy)
    p4 = ( top_flat / 2.0, top_y)

    # Left top edge split similarly (mirror)
    p5 = (-top_flat / 2.0, top_y)
    p6 = (-( (shoulder_w / 2.0) - kink_dx), (top_y - shoulder_y) + (shoulder_y * 0.65) - kink_dy)

    # Left shoulder
    p7 = (-shoulder_w / 2.0, top_y - shoulder_y)

    pts = [p0, p1, p2, p3, p4, p5, p6, p7]

    # --- Build 2D profile and extrude ---
    profile = (
        cq.Workplane("XY")
        .moveTo(*pts[0])
        .lineTo(*pts[1])
        .lineTo(*pts[2])
        .lineTo(*pts[3])
        .lineTo(*pts[4])
        .lineTo(*pts[5])
        .lineTo(*pts[6])
        .lineTo(*pts[7])
        .close()
    )

    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00039777/gpt_generated.stl")