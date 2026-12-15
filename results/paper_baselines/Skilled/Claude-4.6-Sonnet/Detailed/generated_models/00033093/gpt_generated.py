
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.16102    # X dimension
    width  = 0.0729     # Y dimension
    height = 1.5        # Z dimension

    hole_diameter = 0.072899
    hole_radius   = hole_diameter / 2.0

    # Hole positions relative to the left edge and top of the rectangle
    left_hole_from_left   = 0.252909   # distance from left edge to left hole center
    right_hole_from_right = 0.127776   # distance from right edge to right hole center
    holes_from_top        = 0.595655   # distance from top face to hole centers

    # The plate is centered at origin in XY, so:
    # X ranges from -length/2 to +length/2
    # Z ranges from 0 to height (centered=False in Z, or we compute from centered box)

    # Using centered=(True, True, False) so the box sits on XY plane (Z from 0 to height)
    # X center = 0, so left edge is at x = -length/2, right edge at x = +length/2

    left_edge_x  = -length / 2.0
    right_edge_x =  length / 2.0

    # Left hole X position
    left_hole_x  = left_edge_x + left_hole_from_left
    # Right hole X position
    right_hole_x = right_edge_x - right_hole_from_right

    # Holes are at a certain Z from the top
    # Top of plate is at Z = height, so hole Z = height - holes_from_top
    hole_z = height - holes_from_top

    # Y position: centered (Y=0) since width is small and holes go through the width
    hole_y = 0.0

    # --- Build the plate ---
    plate = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))
    )

    # --- Cut the two holes (parallel to Y axis, i.e., through the width) ---
    # Select the front face (max Y) and drill holes through
    plate = (
        plate
        .faces(">Y")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([
            (left_hole_x,  hole_z - height / 2.0),   # local coords on >Y face: X is global X, Y is global Z offset from face center
            (right_hole_x, hole_z - height / 2.0),
        ])
        .hole(hole_diameter)
    )

    return plate

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00033093/gpt_generated.stl")