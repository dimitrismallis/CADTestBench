
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    table_length = 120.0   # table top length (X)
    table_width  = 80.0    # table top width (Y)
    table_top_thickness = 5.0  # thickness of the table top

    leg_size   = 6.0    # square cross-section of each leg
    leg_height = 60.0   # height of each leg

    # Margin: how far inset from the edge each leg center sits
    margin = leg_size / 2.0

    # --- Table Top ---
    result = (
        cq.Workplane("XY")
        .box(table_length, table_width, table_top_thickness, centered=(True, True, False))
    )

    # --- Four Leg Positions (corners, inset by half leg size) ---
    half_l = table_length / 2.0 - margin
    half_w = table_width  / 2.0 - margin

    leg_positions = [
        ( half_l,  half_w),   # front-right
        (-half_l,  half_w),   # front-left
        ( half_l, -half_w),   # back-right
        (-half_l, -half_w),   # back-left
    ]

    # --- Add Each Leg ---
    # Legs hang downward from the bottom of the table top (Z=0),
    # so they extend from Z = -leg_height to Z = 0.
    for (x, y) in leg_positions:
        result = (
            result
            .workplane(offset=0)          # stay at Z=0 (bottom of table top)
            .center(x, y)                 # move to leg position
            .rect(leg_size, leg_size)     # square profile
            .extrude(leg_height, combine="cut" if False else True)  # extrude upward
        )

    # The legs were extruded upward into the table top — instead we want them
    # going downward. We'll rebuild using explicit box placement.

    # Reset and rebuild properly
    # Table top: centered in XY, bottom face at Z=0, top face at Z=table_top_thickness
    table = (
        cq.Workplane("XY")
        .box(table_length, table_width, table_top_thickness, centered=(True, True, False))
    )

    # Each leg: bottom at Z = -leg_height, top at Z = 0 (flush with table bottom)
    for (x, y) in leg_positions:
        leg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(x, y, -leg_height))
            .box(leg_size, leg_size, leg_height, centered=(True, True, False))
        )
        table = table.union(leg)

    return table

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00001817/gpt_generated.stl")