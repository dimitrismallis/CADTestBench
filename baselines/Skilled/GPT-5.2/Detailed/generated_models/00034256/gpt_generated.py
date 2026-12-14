
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (interpreting "units" as mm) ---
    base_len = 0.75
    u_width = 0.30
    wall = 0.075                 # chosen wall thickness to make a clear U-shape
    base_thk = 0.15              # base extrusion height
    total_height = 0.45          # overall height of the clamping bracket
    extra_height = total_height - base_thk

    # "Close the open part of the U-shape with a rectangle that is wider than the U's width by 0.45 units"
    close_extra_w = 0.45
    close_w = u_width + close_extra_w

    # Make the U opening depth (how far the "slot" goes into the base length)
    # Not specified; choose a reasonable value that leaves a back wall.
    slot_depth = base_len * 0.65
    back_wall = base_len - slot_depth

    # --- Build base: a filled-in U footprint (outer rectangle minus inner slot) ---
    # Outer footprint: base_len x u_width
    # Inner slot: (slot_depth) x (u_width - 2*wall), starting from the "open" end (front, +Y)
    # We'll orient length along X, width along Y.
    outer = cq.Workplane("XY").rect(base_len, u_width)

    inner_slot_w = max(0.0, u_width - 2 * wall)
    inner_slot = (
        cq.Workplane("XY")
        .center(-(base_len / 2) + (slot_depth / 2), 0)  # shift slot toward the left so the opening is at -X side
        .rect(slot_depth, inner_slot_w)
    )

    u_filled_profile = outer.cut(inner_slot)

    base = u_filled_profile.extrude(base_thk)

    # --- Add the "closing" rectangle at the open end, taller than the base ---
    # Place it at the open end of the U (left side, -X), spanning wider than the U width.
    close_len = wall * 2.0  # a small thickness along X for the closing bar
    close_bar = (
        cq.Workplane("XY")
        .center(-base_len / 2 + close_len / 2, 0)
        .rect(close_len, close_w)
        .extrude(total_height)
    )

    # --- Add two uprights (clamping arms) on the U walls, extending above the base to total_height ---
    # These are placed along the long sides (±Y) near the open end.
    arm_len = slot_depth * 0.55
    arm_thk_y = wall
    arm = (
        cq.Workplane("XY")
        .center(-base_len / 2 + arm_len / 2 + wall, 0)
        .rect(arm_len, arm_thk_y)
        .extrude(extra_height)
        .translate((0, 0, base_thk))  # start on top of base
    )

    arm_pos = arm.translate((0, (u_width / 2) - (wall / 2), 0))
    arm_neg = arm.translate((0, -(u_width / 2) + (wall / 2), 0))

    final_result = base.union(close_bar).union(arm_pos).union(arm_neg)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00034256/gpt_generated.stl")