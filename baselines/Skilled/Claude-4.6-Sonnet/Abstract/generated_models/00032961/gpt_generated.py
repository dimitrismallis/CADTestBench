
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_length = 120.0   # total length of the brace
    plate_width  = 20.0    # width (diameter of the semi-circular ends)
    plate_thick  = 4.0     # extrusion thickness
    hole_dia     = 6.0     # diameter of the mounting holes
    hole_offset  = 10.0    # distance from each end center to hole center

    radius = plate_width / 2.0          # 10 mm
    # The straight section length between the two semi-circle centers
    straight_len = plate_length - plate_width   # 100 mm

    # --- 2D Profile: stadium / discorectangle shape ---
    # Draw as a closed wire: two straight edges + two semi-circular arcs
    # Centers of the two arcs are at (-straight_len/2, 0) and (+straight_len/2, 0)
    cx_left  = -straight_len / 2.0   # -50
    cx_right =  straight_len / 2.0   #  +50

    profile = (
        cq.Workplane("XY")
        .moveTo(cx_left,  -radius)
        .hLineTo(cx_right)                                          # bottom straight edge
        .threePointArc(
            (cx_right + radius, 0),
            (cx_right,  radius)
        )                                                           # right semi-circle
        .hLineTo(cx_left)                                           # top straight edge
        .threePointArc(
            (cx_left - radius, 0),
            (cx_left, -radius)
        )                                                           # left semi-circle
        .close()
        .extrude(plate_thick)
    )

    # --- Holes near each semi-circle center ---
    # Left hole: centered at (cx_left, 0) on the top face
    # Right hole: centered at (cx_right, 0) on the top face
    result = (
        profile
        .faces(">Z").workplane()
        .pushPoints([
            (cx_left,  0),
            (cx_right, 0),
        ])
        .hole(hole_dia)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00032961/gpt_generated.stl")