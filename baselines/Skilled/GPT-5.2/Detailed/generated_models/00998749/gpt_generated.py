
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_w = 0.440093          # base rectangle width (X)
    base_l = 0.143395          # base rectangle height/length (Y)
    base_h = 0.143395          # base extrusion depth (Z)

    inner_w = 0.382387         # inner rectangle width (X)
    inner_l = 0.721321         # inner rectangle length (Y)  (note: larger than outer Y per prompt)

    wall_h = 0.131228          # wall extrusion height (Z)
    inside_corner_r = 0.017381 # inside corner fillet radius

    # --- Base ---
    base = cq.Workplane("XY").rect(base_w, base_l).extrude(base_h)

    # --- Walls: ring between outer and inner rectangles on top face ---
    # Create a face with a hole by drawing outer then inner (inner becomes a hole wire)
    walls = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(base_w, base_l)
        .rect(inner_w, inner_l)
        .extrude(wall_h)
    )

    # --- Round the inside vertical edges of the wall (fillet) ---
    # Select vertical edges that belong to the inner opening by using a bounding box
    # around the inner rectangle extents.
    x0, x1 = -inner_w / 2.0, inner_w / 2.0
    y0, y1 = -inner_l / 2.0, inner_l / 2.0
    z0, z1 = base_h, base_h + wall_h

    walls = (
        walls
        .edges("|Z")
        .edges(cq.selectors.BoxSelector((x0, y0, z0), (x1, y1, z1)))
        .fillet(inside_corner_r)
    )

    # --- Final translation to requested center position ---
    # Use "length" as X size and "width" as Y size per prompt's translation formula.
    length = base_w
    width = base_l
    height = base_h + wall_h

    tx = length / 2.0 - 0.030417
    ty = width / 2.0 - 0.030417 + 0.001564
    tz = height / 2.0

    final_result = walls.translate((tx, ty, tz))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998749/gpt_generated.stl")