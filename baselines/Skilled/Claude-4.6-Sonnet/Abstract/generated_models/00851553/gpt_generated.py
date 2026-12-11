
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Tabletop dimensions
    top_length = 120.0   # length (X direction)
    top_width  = 40.0    # width (Y direction) — length ≈ 3× width
    top_depth  = 40.0    # extrusion height (Z) = width
    wall_thickness = 3.0 # shell wall thickness

    # Leg dimensions
    leg_width  = 8.0     # leg cross-section width (X direction)
    leg_thick  = 8.0     # leg cross-section depth (Y direction)
    leg_height = 24.0    # leg height ≈ 3× leg_width
    leg_extrude = 2.0    # marginal extrusion (thin slab legs)

    # Recalculate: legs are rectangular slabs
    # leg cross section: leg_width (along X) × leg_thick (along Y)
    # leg_height ≈ 3 × leg_width  → use leg_width=8, leg_height=24
    # legs sit centered in Y, at left and right ends of the tabletop

    # Rod parameters
    rod_diameter = leg_thick * 0.85   # marginally less than leg width
    rod_radius   = rod_diameter / 2.0

    # --- Tabletop (hollow box) ---
    # Create a solid box first, then shell it (open top and bottom removed)
    tabletop = (
        cq.Workplane("XY")
        .box(top_length, top_width, top_depth, centered=(True, True, False))
    )

    # Shell: remove top face to make it open-top hollow surface
    tabletop = (
        tabletop
        .faces(">Z")
        .shell(-wall_thickness)
    )

    # --- Legs ---
    # Legs are centered in Y (same center as tabletop),
    # positioned at left (−X) and right (+X) ends,
    # hanging down from the bottom of the tabletop (Z=0 down to Z=−leg_height)

    # Left leg: centered at x = -(top_length/2 - leg_width/2)
    left_leg_x  = -(top_length / 2 - leg_width / 2)
    right_leg_x =  (top_length / 2 - leg_width / 2)
    leg_y       = 0.0  # centered in Y

    left_leg = (
        cq.Workplane("XY")
        .center(left_leg_x, leg_y)
        .rect(leg_width, leg_thick)
        .extrude(leg_height)
        .translate((0, 0, -leg_height))
    )

    right_leg = (
        cq.Workplane("XY")
        .center(right_leg_x, leg_y)
        .rect(leg_width, leg_thick)
        .extrude(leg_height)
        .translate((0, 0, -leg_height))
    )

    # --- Connecting Rod ---
    # Rod runs along X axis, connecting bottom of left leg to bottom of right leg
    # Bottom of legs is at Z = -leg_height, rod center at Z = -leg_height + rod_radius
    rod_z      = -leg_height + rod_radius
    rod_length = right_leg_x - left_leg_x  # distance between leg centers

    rod = (
        cq.Workplane("YZ")
        .center(0, rod_z)
        .circle(rod_radius)
        .extrude(rod_length / 2)   # extrude both ways
    )
    # Extrude in both directions to span between legs
    rod = (
        cq.Workplane("YZ")
        .workplane(offset=0)
        .center(0, rod_z)
        .circle(rod_radius)
        .extrude(rod_length

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00851553/gpt_generated.stl")