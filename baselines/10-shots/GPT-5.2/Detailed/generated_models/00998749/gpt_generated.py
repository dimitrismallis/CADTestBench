
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_w = 0.440093   # X (width)
    base_l = 0.143395   # Y (height/length in prompt wording)
    base_h = 0.143395   # Z (base extrusion depth)

    # Wall sketch dimensions (inner opening)
    inner_w = 0.382387
    inner_l = 0.721321  # Note: larger than outer Y dimension; still used as requested

    wall_h = 0.131228
    inside_r = 0.017381

    # Build base
    base = (
        cq.Workplane("XY")
        .rect(base_w, base_l)
        .extrude(base_h)
    )

    # Walls: sketch two concentric rectangles on top face and extrude up
    walls = (
        base.faces(">Z").workplane()
        .rect(base_w, base_l)
        .rect(inner_w, inner_l)
        .extrude(wall_h)
    )

    # Round (or chamfer-like) the *inside* top edges of the wall opening
    # Select edges belonging to the inner opening on the top of the walls
    walls = (
        walls
        .faces(">Z").workplane()
    )
    # More reliable selection: fillet vertical edges that bound the inner opening
    # by picking edges parallel to Z near the model center.
    result = (
        walls
        .edges("|Z")
        .filter(lambda e: e.Center().x**2 + e.Center().y**2 < (max(base_w, base_l, inner_w, inner_l) * 0.5) ** 2)
        .fillet(inside_r)
    )

    # Final translation as requested
    # Interpret "length" as outer Y (base_l), "width" as outer X (base_w), "height" as total height
    total_h = base_h + wall_h
    tx = base_l / 2.0 - 0.030417
    ty = base_w / 2.0 - 0.030417 + 0.001564
    tz = total_h / 2.0

    final_result = result.translate((tx, ty, tz))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998749/gpt_generated.stl")