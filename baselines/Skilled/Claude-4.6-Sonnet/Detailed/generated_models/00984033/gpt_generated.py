
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5
    width = 0.017559
    height = 0.546823
    hole_diameter = 0.301003
    hole_radius = hole_diameter / 2

    # Distance from left edge to first hole center
    dist_from_left = 0.446488
    # Distance from top edge to hole center
    dist_from_top = 0.050167

    # Spacing between hole centers = diameter + additional gap
    hole_spacing = hole_diameter + 0.050167

    # Number of holes
    num_holes = 3

    # --- Build the base plate ---
    # Box centered at origin by default
    # length along X, width along Y (thickness), height along Z
    plate = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Compute hole positions ---
    # The plate is centered at origin:
    # X ranges from -length/2 to +length/2
    # Z ranges from -height/2 to +height/2
    # "Left edge" = -length/2, "Top edge" = +height/2

    left_edge_x = -length / 2
    top_edge_z = height / 2

    # First hole center
    x0 = left_edge_x + dist_from_left
    z0 = top_edge_z - dist_from_top

    # Hole centers along X
    hole_centers = []
    for i in range(num_holes):
        x = x0 + i * hole_spacing
        z = z0
        hole_centers.append((x, z))

    # --- Cut holes through the plate (along Y axis / width direction) ---
    # Select the top face in Y direction (face with normal in +Y)
    # Holes go through the width (Y direction)
    for (hx, hz) in hole_centers:
        plate = (
            plate
            .faces(">Y")
            .workplane()
            .center(hx, hz)
            .circle(hole_radius)
            .cutThruAll()
        )

    # --- Rotate 180 degrees around Z-axis ---
    plate = plate.rotate((0, 0, 0), (0, 0, 1), 180)

    return plate

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00984033/gpt_generated.stl")