
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    u_len = 0.75
    u_wid = 0.199115
    height = 0.165929

    # Define a rectangular U-shape by subtracting an inner rectangle from an outer rectangle
    # Choose a reasonable wall thickness relative to the given width
    wall = 0.05  # creates the "U" walls; adjust if needed
    # Ensure inner dimensions stay positive
    inner_len = max(u_len - 2 * wall, u_len * 0.2)
    inner_wid = max(u_wid - wall, u_wid * 0.2)

    # Create U-shaped solid (outer rectangle minus inner rectangle shifted upward to open the top)
    u_solid = (
        cq.Workplane("XY")
        .rect(u_len, u_wid)
        .extrude(height)
    )

    # Cut the inner pocket to form a U (open toward +Y)
    # Place the inner cut so it leaves a bottom bar of thickness `wall`
    # Outer extends from y = [-u_wid/2, +u_wid/2]
    # Inner extends from y = [-inner_wid/2, +inner_wid/2] about its own center;
    # shifting it up makes the top open.
    y_shift = wall / 2.0
    u_solid = (
        u_solid
        .faces(">Z").workplane()
        .center(0, y_shift)
        .rect(inner_len, inner_wid)
        .cutBlind(-height)
    )

    # Square/rectangular tabs at bottom-left and bottom-right corners (slight overlap)
    tab_x = 0.126106
    tab_y = 0.225664
    overlap = 0.01  # small overlap into the U-shape

    # Compute bottom-left and bottom-right corner anchor points of outer U rectangle
    left_x = -u_len / 2.0
    right_x = u_len / 2.0
    bottom_y = -u_wid / 2.0

    # Place each tab so it overlaps inward in X and upward in Y from the bottom corners
    left_tab_center = (
        left_x + tab_x / 2.0 - overlap,   # overlap into the U from the left
        bottom_y + tab_y / 2.0 + overlap  # overlap into the U from the bottom
    )
    right_tab_center = (
        right_x - tab_x / 2.0 + overlap,  # overlap into the U from the right
        bottom_y + tab_y / 2.0 + overlap  # overlap into the U from the bottom
    )

    left_tab = (
        cq.Workplane("XY")
        .center(left_tab_center[0], left_tab_center[1])
        .rect(tab_x, tab_y)
        .extrude(height)
    )

    right_tab = (
        cq.Workplane("XY")
        .center(right_tab_center[0], right_tab_center[1])
        .rect(tab_x, tab_y)
        .extrude(height)
    )

    final_result = u_solid.union(left_tab).union(right_tab)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00300037/gpt_generated.stl")