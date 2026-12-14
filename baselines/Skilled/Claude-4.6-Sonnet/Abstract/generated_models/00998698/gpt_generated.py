
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    desk_length = 160.0
    desk_width  = 80.0
    top_thickness = 6.0
    corner_cut = 12.0  # size of the right-angle triangle cut at each corner

    leg_flat_to_flat = 28.0  # hexagon flat-to-flat diameter
    leg_height = 70.0        # how far the legs protrude outward (downward in inverted desk)

    # Hexagon circumradius from flat-to-flat (apothem = flat_to_flat/2)
    hex_apothem = leg_flat_to_flat / 2.0
    hex_radius  = hex_apothem / math.cos(math.radians(30))  # circumradius

    # Leg centre positions: symmetrically placed near each end of the desk surface
    leg_offset_x = desk_length / 2.0 - hex_radius * 1.5
    leg_offset_y = 0.0

    # --- Build the octagonal desk top surface ---
    # Start with a rectangle and cut triangles from each corner
    # Corner cut: right-angle triangle with legs = corner_cut
    # We'll build the octagon profile by tracing the outline

    half_l = desk_length / 2.0
    half_w = desk_width  / 2.0
    c = corner_cut

    # Octagon vertices (clockwise from top-left, going around):
    # Top edge (left to right): (-half_l+c, half_w) -> (half_l-c, half_w)
    # Top-right corner cut:     (half_l-c, half_w) -> (half_l, half_w-c)
    # Right edge:               (half_l, half_w-c) -> (half_l, -half_w+c)
    # Bottom-right corner cut:  (half_l, -half_w+c) -> (half_l-c, -half_w)
    # Bottom edge:              (half_l-c, -half_w) -> (-half_l+c, -half_w)
    # Bottom-left corner cut:   (-half_l+c, -half_w) -> (-half_l, -half_w+c)
    # Left edge:                (-half_l, -half_w+c) -> (-half_l, half_w-c)
    # Top-left corner cut:      (-half_l, half_w-c) -> (-half_l+c, half_w)

    octagon_pts = [
        (-half_l + c,  half_w),
        ( half_l - c,  half_w),
        ( half_l,      half_w - c),
        ( half_l,     -half_w + c),
        ( half_l - c, -half_w),
        (-half_l + c, -half_w),
        (-half_l,     -half_w + c),
        (-half_l,      half_w - c),
    ]

    # Build the octagonal profile using the Sketch API
    desk_top = (
        cq.Workplane("XY")
        .sketch()
        .polygon(octagon_pts, mode="a")
        .finalize()
        .extrude(top_thickness)
    )

    # --- Build hexagonal legs ---
    # The desk is "inverted" so the flat surface is on top (at z=0 to z=top_thickness)
    # and the legs protrude downward (in -Z direction).
    # We place the legs on the bottom face of the desk top and extrude downward.

    # Select the bottom face (at z=0) and place hexagons
    legs = (
        desk_top
        .faces("<Z")
        .workplane()
        .pushPoints([
            ( leg_offset_x, leg_offset_y),
            (-leg_offset_x, leg_offset_y),
        ])
        .polygon(6, hex_radius * 

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998698/gpt_generated.stl")