
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    hex_radius = 20.0      # Circumradius of the hexagon (mm)
    hex_height = 10.0      # Height of the hexagon extrusion (mm)
    square_side = 20.0     # Side length of the square (mm)
    square_height = 15.0   # Height of the square extrusion (mm)
    square_rotation = 15.0 # Rotation angle in degrees (avoids parallel edges with hex)

    # --- Step 1: Create the hexagonal base ---
    # A regular hexagon with flat edges; vertices at angles 0, 60, 120, ...
    hex_points = [
        (hex_radius * math.cos(math.radians(angle)),
         hex_radius * math.sin(math.radians(angle)))
        for angle in range(0, 360, 60)
    ]

    hexagon = (
        cq.Workplane("XY")
        .polygon(6, hex_radius * 2)   # polygon takes nSides and diameter
        .extrude(hex_height)
    )

    # --- Step 2: Create the square on top, rotated to avoid parallel edges ---
    # The hexagon has edges at 0°, 60°, 120°, etc.
    # Rotating the square by 15° ensures none of its edges (at 15°, 105°, etc.)
    # are parallel to the hexagon edges.
    square = (
        cq.Workplane("XY")
        .workplane(offset=hex_height)          # Start on top of the hexagon
        .transformed(rotate=cq.Vector(0, 0, square_rotation))
        .rect(square_side, square_side)
        .extrude(square_height)
    )

    # --- Step 3: Combine the two shapes ---
    result = hexagon.union(square)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997785/gpt_generated.stl")