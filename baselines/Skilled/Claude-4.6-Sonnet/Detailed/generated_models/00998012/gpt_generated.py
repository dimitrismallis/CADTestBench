
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 0.9375
    base_width  = 1.5
    base_height = 0.375

    l_arm1_length = 0.234375   # width of the vertical arm of the L
    l_arm1_height = 0.328125   # height of the L extrusion
    l_arm2_length = base_length  # full length of the horizontal arm

    # --- Base Block ---
    # Centered on XY plane, extruded upward
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # --- L-shaped profile ---
    # The L-shape sits on top of the base block.
    # We'll build the L profile in 2D, then extrude it.
    #
    # The base block spans:
    #   X: -base_length/2  to  +base_length/2
    #   Y: -base_width/2   to  +base_width/2
    #
    # We align the L to one corner, e.g. the corner at
    #   X = -base_length/2, Y = -base_width/2
    #
    # L-shape vertices (in absolute XY, relative to base block center):
    #
    #   The L has:
    #     - A horizontal arm: full base_length wide, l_arm1_length tall (in Y)
    #     - A vertical arm:   l_arm1_length wide (in X), full base_width tall (in Y)
    #
    # Corner at bottom-left of base: (-base_length/2, -base_width/2)
    #
    # L vertices (going around the profile):
    #   P0: (-base_length/2,  -base_width/2)          bottom-left
    #   P1: ( base_length/2,  -base_width/2)          bottom-right
    #   P2: ( base_length/2,  -base_width/2 + l_arm1_length)  inner bottom-right
    #   P3: (-base_length/2 + l_arm1_length, -base_width/2 + l_arm1_length)  inner corner
    #   P4: (-base_length/2 + l_arm1_length,  base_width/2)   inner top-right of vertical arm
    #   P5: (-base_length/2,  base_width/2)            top-left
    #   back to P0

    x0 = -base_length / 2
    x1 =  base_length / 2
    x2 = -base_length / 2 + l_arm1_length

    y0 = -base_width / 2
    y1 =  base_width / 2
    y2 = -base_width / 2 + l_arm1_length

    l_profile_pts = [
        (x0, y0),   # P0 bottom-left
        (x1, y0),   # P1 bottom-right
        (x1, y2),   # P2 inner bottom-right
        (x2, y2),   # P3 inner corner
        (x2, y1),   # P4 inner top
        (x0, y1),   # P5 top-left
    ]

    # Build the L-shaped wire on the top face of the base block
    l_block = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .moveTo(l_profile_pts[0][0], l_profile_pts[0][1])
        .lineTo(l_profile_pts[1][0], l_profile_pts[1][1])
        .lineTo(l_profile_pts[2][0], l_profile_pts[2][1])
        .lineTo(l_profile_pts[3][0],

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998012/gpt_generated.stl")