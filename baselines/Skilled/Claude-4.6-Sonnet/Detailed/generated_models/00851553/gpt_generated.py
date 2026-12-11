
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    top_length = 1.05974
    top_width = 0.362338
    top_height = 0.362338  # depth = width

    hollow_length = 0.954546
    hollow_width = 0.261039
    hollow_depth = 0.314632

    leg_length = 0.041039
    leg_width = 0.136796
    leg_height = 0.314632

    rod_diameter = 0.108522
    rod_radius = rod_diameter / 2.0

    # --- Upper part (tabletop box) ---
    # Centered at origin, extends from -top_height/2 to +top_height/2 in Z
    tabletop = (
        cq.Workplane("XY")
        .box(top_length, top_width, top_height, centered=(True, True, True))
    )

    # --- Hollow out the inside ---
    # The hollow is cut from the top face downward by hollow_depth
    # Hollow centered in X and Y, cut from top
    hollow_z_start = top_height / 2.0  # top face Z
    hollow_z_center = hollow_z_start - hollow_depth / 2.0

    tabletop = (
        tabletop
        .faces(">Z")
        .workplane()
        .rect(hollow_length, hollow_width)
        .cutBlind(hollow_depth)
    )

    # --- Legs ---
    # Legs are on the left and right sides of the tabletop bottom
    # Bottom of tabletop is at Z = -top_height/2
    # Legs hang below the tabletop bottom
    # Leg centered in Y, positioned at left and right ends in X

    # X positions for legs: near the left and right ends of the tabletop
    # The tabletop spans from -top_length/2 to +top_length/2 in X
    # Place legs so their outer face aligns with the tabletop ends
    # Leg center X = ±(top_length/2 - leg_length/2)
    leg_x_offset = top_length / 2.0 - leg_length / 2.0

    # Legs sit below the tabletop: bottom of tabletop at -top_height/2
    # Leg center Z = -top_height/2 - leg_height/2
    leg_z_center = -top_height / 2.0 - leg_height / 2.0

    # Left leg
    left_leg = (
        cq.Workplane("XY")
        .box(leg_length, leg_width, leg_height, centered=(True, True, True))
        .translate((-leg_x_offset, 0, leg_z_center))
    )

    # Right leg
    right_leg = (
        cq.Workplane("XY")
        .box(leg_length, leg_width, leg_height, centered=(True, True, True))
        .translate((leg_x_offset, 0, leg_z_center))
    )

    # --- Rod connecting the legs ---
    # Rod runs along X axis between the two legs
    # Rod center Z: near the bottom of the legs
    # Bottom of legs at: leg_z_center - leg_height/2 = -top_height/2 - leg_height
    # Place rod center slightly above the bottom of the legs
    rod_z = -top_height / 2.0 - leg_height + rod_radius + 0.005

    # Rod length = distance between inner faces of legs
    # Inner face of left leg at X = -leg_x_offset + leg_length/2
    # Inner face of right leg at X = leg_x_offset - leg_length/2
    rod_length = (leg_x_offset - leg_length / 2.0) * 2.0

    # Rod is a cylinder along X axis
    rod = (
        cq.Workplane("YZ")
        .circle(rod_radius

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00851553/gpt_generated.stl")