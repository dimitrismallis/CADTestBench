
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Overall "U" footprint
    outer_w = 120.0          # overall width (X)
    outer_h = 80.0           # overall height (Y)

    # Thickness of the horizontal (top) section of the U
    top_thk = 14.0

    # Upright columns are slightly wider than the top section
    top_leg_thk = 16.0       # thickness of the legs at the top (near the horizontal section)
    leg_extra = 4.0          # additional thickness at the bottom of each leg (makes legs "wider" overall)

    # Extrusion depth (table "length")
    depth = 60.0             # along +Z

    # --- Build a U-shaped 2D profile on XY, then extrude ---
    # Outer rectangle minus inner cutout gives a U.
    # To make the uprights slightly wider than the horizontal section, we:
    # 1) create a base U with leg thickness = top_leg_thk
    # 2) add two small rectangles at the bottom of each leg to widen them (leg_extra)
    inner_w = outer_w - 2.0 * top_leg_thk
    inner_h = outer_h - top_thk

    if inner_w <= 0 or inner_h <= 0:
        raise ValueError("Invalid dimensions: inner cutout would be non-positive.")

    # Base U profile
    base_u = (
        cq.Workplane("XY")
        .rect(outer_w, outer_h)
        .rect(inner_w, inner_h)
        .cutThruAll()  # cuts the inner rectangle from the outer wire (2D boolean)
    )

    # Widen the legs near the bottom by adding material to each leg
    # These pads sit at the bottom corners, extending inward by leg_extra.
    pad_w = leg_extra
    pad_h = outer_h - top_thk  # height of the legs portion

    left_pad = (
        cq.Workplane("XY")
        .center(-outer_w / 2.0 + top_leg_thk / 2.0 - pad_w / 2.0, -outer_h / 2.0 + pad_h / 2.0)
        .rect(pad_w, pad_h)
    )
    right_pad = (
        cq.Workplane("XY")
        .center(outer_w / 2.0 - top_leg_thk / 2.0 + pad_w / 2.0, -outer_h / 2.0 + pad_h / 2.0)
        .rect(pad_w, pad_h)
    )

    profile = base_u.union(left_pad).union(right_pad)

    # Extrude to form the inverted-table-like solid
    final_result = profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00985066/gpt_generated.stl")