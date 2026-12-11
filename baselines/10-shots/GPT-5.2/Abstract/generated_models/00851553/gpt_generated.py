
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (all in mm) ---
    # Upper "bench" (a hollow rectangular frame)
    top_w = 60.0                 # width (Y)
    top_l = 3.0 * top_w          # length (X) ~ 3x width
    top_depth = top_w            # extrusion depth (Z) equals width
    wall = 6.0                   # wall thickness for hollowing

    # Legs (rectangular prisms, perpendicular to top)
    leg_w = 18.0                 # leg width (Y)
    leg_l = 3.0 * leg_w          # leg length (X) ~ 3x width
    leg_h = 70.0                 # leg height (Z)
    leg_inset = 10.0             # inset from each end of the top along X

    # Rod connecting bottoms of legs
    rod_d = 0.9 * leg_w          # marginally less than leg width
    rod_clearance = 2.0          # keep rod slightly above absolute bottom

    # --- Build top as a hollow box/frame ---
    top = (
        cq.Workplane("XY")
        .rect(top_l, top_w)
        .extrude(top_depth)
        # Hollow from the top face downward, leaving a bottom thickness = wall
        .faces(">Z").shell(-wall)
    )

    # --- Legs: placed under the top, left and right along X ---
    # Top spans X in [-top_l/2, +top_l/2]. Place legs near ends.
    x_left = -top_l / 2 + leg_inset + leg_l / 2
    x_right = top_l / 2 - leg_inset - leg_l / 2

    legs = (
        cq.Workplane("XY")
        # Create legs with their top faces at Z=0, then move them up to meet bottom of top
        .workplane(offset=0)
        .pushPoints([(x_left, 0.0), (x_right, 0.0)])
        .rect(leg_l, leg_w)
        .extrude(leg_h)
        # Move legs so their top touches the bottom of the top part (which starts at Z=0 and goes up)
        .translate((0, 0, -leg_h))
    )

    # --- Rod connecting the bottoms of the legs ---
    # Put rod along X between leg centers, located near the bottom of legs.
    rod_z = -leg_h + rod_d / 2 + rod_clearance
    rod_len = (x_right - x_left)  # span between leg centers

    rod = (
        cq.Workplane("YZ")
        .center(0, rod_z)          # in YZ plane: (Y, Z)
        .circle(rod_d / 2)
        .extrude(rod_len)
        .translate((x_left, 0, 0)) # start at left leg center, extrude +X to right
    )

    final_result = top.union(legs).union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00851553/gpt_generated.stl")