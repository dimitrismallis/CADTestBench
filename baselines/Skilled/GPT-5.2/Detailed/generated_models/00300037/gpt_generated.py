
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    u_len = 0.75
    u_wid = 0.199115
    height = 0.165929

    sq_x = 0.126106
    sq_y = 0.225664

    # Small overlap so the squares intersect the U at the bottom corners
    overlap = 0.01

    # --- Build a simple rectangular "U-shaped" frame profile ---
    # Outer rectangle: u_len x u_wid
    # Inner cutout: leaves side walls and a bottom bar (open at the top)
    wall = u_wid * 0.25          # side wall thickness
    bottom = u_wid * 0.35        # bottom bar thickness

    inner_len = u_len - 2 * wall
    inner_wid = u_wid - bottom

    # Inner cutout is shifted upward so the top is open (a "U" channel)
    inner_center_y = (bottom / 2.0)

    u_solid = (
        cq.Workplane("XY")
        .rect(u_len, u_wid)
        .rect(inner_len, inner_wid)
        .extrude(height, combine=False)
    )

    # Cut the inner rectangle to form the U-shape
    u_solid = (
        cq.Workplane("XY")
        .rect(u_len, u_wid)
        .extrude(height)
        .cut(
            cq.Workplane("XY")
            .center(0, inner_center_y)
            .rect(inner_len, inner_wid)
            .extrude(height)
        )
    )

    # --- Add two overlapping rectangles (called "squares" in prompt) at bottom corners ---
    # U outer bounds in XY:
    # X: [-u_len/2, +u_len/2], Y: [-u_wid/2, +u_wid/2]
    x_left = -u_len / 2.0 + sq_x / 2.0 - overlap
    x_right = u_len / 2.0 - sq_x / 2.0 + overlap
    y_bottom = -u_wid / 2.0 + sq_y / 2.0 - overlap

    squares = (
        cq.Workplane("XY")
        .pushPoints([(x_left, y_bottom), (x_right, y_bottom)])
        .rect(sq_x, sq_y)
        .extrude(height)
    )

    final_result = u_solid.union(squares)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00300037/gpt_generated.stl")