
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the upper part (tabletop frame)
    top_length = 1.05974
    top_width = 0.362338
    top_depth = 0.362338  # extrusion depth equals width

    # Hollow cutout dimensions
    cut_length = 0.954546
    cut_width = 0.261039
    cut_depth = 0.314632

    # Leg dimensions
    leg_length = 0.041039
    leg_width = 0.136796
    leg_height = 0.314632

    # Rod dimensions
    rod_diameter = 0.108522
    rod_radius = rod_diameter / 2.0

    # --- Upper part (tabletop frame) ---
    # Create the outer box
    top = (
        cq.Workplane("XY")
        .box(top_length, top_width, top_depth, centered=True)
    )

    # Cut out the hollow interior from the top face downward
    # The cutout goes from the top surface down by cut_depth
    # Center the cutout in XY, offset in Z so it cuts from the top
    top = (
        top
        .faces(">Z").workplane()
        .rect(cut_length, cut_width)
        .cutBlind(cut_depth)
    )

    # --- Legs ---
    # The top box is centered at Z=0, so its bottom face is at Z = -top_depth/2
    # Legs hang below the top box bottom face
    # Leg bottom face is at Z = -top_depth/2 - leg_height
    # Leg center Z = -top_depth/2 - leg_height/2

    leg_center_z = -top_depth / 2.0 - leg_height / 2.0

    # Left leg: centered at X = -(top_length/2 - leg_length/2)
    # We want legs on the left and right ends, centered in Y
    left_leg_x = -(top_length / 2.0 - leg_length / 2.0)
    right_leg_x = (top_length / 2.0 - leg_length / 2.0)

    left_leg = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(left_leg_x, 0, leg_center_z))
        .box(leg_length, leg_width, leg_height, centered=True)
    )

    right_leg = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(right_leg_x, 0, leg_center_z))
        .box(leg_length, leg_width, leg_height, centered=True)
    )

    # --- Connecting rod ---
    # Rod connects the bottom of the left and right legs
    # Rod center Z = bottom of legs + rod_radius (near bottom end)
    rod_z = -top_depth / 2.0 - leg_height + rod_radius + 0.005  # slightly above bottom

    # Rod length = distance between inner faces of legs
    # Inner face of left leg: left_leg_x + leg_length/2
    # Inner face of right leg: right_leg_x - leg_length/2
    rod_length = right_leg_x - leg_length / 2.0 - (left_leg_x + leg_length / 2.0)

    # Rod runs along X axis, centered at X=0, Y=0
    rod = (
        cq.Workplane("YZ")
        .transformed(offset=cq.Vector(0, 0, rod_z))
        .circle(rod_radius)
        .extrude(rod_length / 2.0, both=True)
    )

    # Combine all parts
    result = top.union(left_leg).union(right_leg).union(rod)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00851553/gpt_generated.stl")