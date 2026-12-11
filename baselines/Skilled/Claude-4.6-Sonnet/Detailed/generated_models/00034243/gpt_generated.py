
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    main_diameter = 1.5
    main_radius = main_diameter / 2.0       # 0.75
    main_height = 0.1

    hole_diameter = 0.1124
    hole_radius = hole_diameter / 2.0       # 0.0562

    padding = 0.041187

    # Offset from center for each hole:
    # half the main radius - half the hole diameter - padding
    offset = (main_radius / 2.0) - hole_radius - padding
    # offset = 0.375 - 0.0562 - 0.041187 = 0.277613

    # --- Build main cylinder ---
    result = cq.Workplane("XY").cylinder(main_height, main_radius)

    # --- Add four holes in a square layout ---
    # Holes are at (+offset, +offset), (-offset, +offset),
    #              (-offset, -offset), (+offset, -offset)
    hole_positions = [
        ( offset,  offset),
        (-offset,  offset),
        (-offset, -offset),
        ( offset, -offset),
    ]

    result = (
        result
        .faces(">Z")
        .workplane()
        .pushPoints(hole_positions)
        .hole(hole_diameter)
    )

    # --- Rotate 45 degrees around Z-axis (diagonal alignment) ---
    result = result.rotate((0, 0, 0), (0, 0, 1), 45)

    # --- Rotate 90 degrees around Y-axis ---
    result = result.rotate((0, 0, 0), (0, 1, 0), 90)

    # --- Center the part in 3D space ---
    # After rotating 90° around Y, the cylinder's axis is now along X.
    # The cylinder height (0.1) is now along X, so shift by half height in X.
    # The cylinder was centered at origin before rotation, so it remains centered.
    # Adjust position: shift by half the height along X to re-center if needed.
    bb = result.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2.0
    cy = (bb.ymin + bb.ymax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    result = result.translate((-cx, -cy, -cz))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00034243/gpt_generated.stl")