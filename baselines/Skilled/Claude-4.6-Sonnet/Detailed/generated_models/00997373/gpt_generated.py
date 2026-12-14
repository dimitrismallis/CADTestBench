
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5
    width = 0.016304
    height = 1.22283

    hole_diameter = 0.130435
    hole_radius = hole_diameter / 2.0

    # Spacing between hole centers
    hole_spacing = 0.195652

    # Distance from the left edge to the center of the first hole
    first_hole_from_left = 0.433378

    # Number of holes
    num_holes = 3

    # --- Base Box ---
    # Box centered at origin: X from -length/2 to +length/2, Y from -width/2 to +width/2, Z from -height/2 to +height/2
    result = cq.Workplane("XY").box(length, width, height)

    # --- Holes ---
    # Holes are aligned along the height (Z axis), so they are drilled through the width (Y axis).
    # We use the YZ face (side face perpendicular to X) — actually we drill through the width (Y direction).
    # The holes go through the width, so we work on the XZ plane and drill in the Y direction.
    # 
    # Hole centers in X (relative to box center at origin):
    # Box left edge is at x = -length/2
    # First hole center: x = -length/2 + first_hole_from_left
    # Subsequent holes spaced by hole_spacing

    left_edge_x = -length / 2.0

    hole_x_positions = [
        left_edge_x + first_hole_from_left + i * hole_spacing
        for i in range(num_holes)
    ]

    # Holes are positioned "towards one side" in Z — we place them near the bottom
    # The prompt says "positioned towards one side" along height, but spaced along height.
    # Re-reading: holes are spaced along height (Z), and positioned towards one side in X.
    # Actually, re-reading more carefully:
    # "aligned along the height" = the row of holes runs along the height direction (Z)
    # "positioned towards one side" = towards one side in X (the first_hole_from_left offset)
    # "spaced such that center of each hole is separated by 0.195652" = spacing in Z
    # "first hole placed 0.433378 units from the left edge" = X position
    # "holes are centered through the width" = drilled through Y axis
    #
    # So holes are drilled through Y, positioned at specific X, and spaced in Z.
    # Let's reinterpret: holes are in a vertical column (spaced in Z), at a fixed X position.

    # Fixed X position for all holes (first_hole_from_left from left edge)
    hole_x = left_edge_x + first_hole_from_left

    # Z positions: place holes towards the bottom, starting from near bottom edge
    bottom_edge_z = -height / 2.0
    # Place first hole with some margin from bottom, then space upward
    # "towards one side" in Z — start near bottom
    first_hole_z_offset = hole_spacing  # one spacing from bottom edge as margin
    hole_z_positions = [
        bottom_edge_z + first_hole_z_offset + i * hole_spacing
        for i in range(num_holes)
    ]

    # Drill holes through the width (Y direction) using the XZ workplane face
    # Use the face with normal in +Y direction
    result = (
        result
        .faces(">Y")
        .workplane()
        .pushPoints([(hole_x, z) for z, hole_x in
                     [(hole_z_positions[i], hole_x) for i in range(num_holes)]])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997373/gpt_generated.stl")