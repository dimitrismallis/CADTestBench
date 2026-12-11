
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base = 40.0          # base of the right-angled triangle
    height = 90.0        # height ~ more than twice the base
    thickness = 5.0      # wall thickness of the hollow rack
    extrude_depth = 8.0  # extrusion depth (rack thickness)
    corner_radius = 3.0  # fillet radius for inner/outer corners

    # --- Outer triangle vertices (right angle at origin) ---
    # Right angle at bottom-left, base along X, height along Y
    outer_pts = [
        (0.0,    0.0),       # right-angle corner
        (base,   0.0),       # bottom-right corner
        (0.0,    height),    # top corner
    ]

    # --- Inner triangle vertices (offset inward) ---
    # For a right-angled triangle, inward offsets differ per edge:
    #   - bottom edge (along +Y normal): shift up by thickness
    #   - left edge   (along +X normal): shift right by thickness
    #   - hypotenuse: shift inward (toward origin) by thickness
    #
    # Compute inward offset for hypotenuse direction:
    # Hypotenuse goes from (base, 0) to (0, height)
    # Outward normal of hypotenuse (pointing away from origin):
    hyp_dx = 0.0 - base
    hyp_dy = height - 0.0
    hyp_len = math.sqrt(hyp_dx**2 + hyp_dy**2)
    # Outward normal (rotate hyp vector 90° clockwise):
    nx = hyp_dy / hyp_len   # +height/len
    ny = -hyp_dx / hyp_len  # +base/len

    # Inward offset along hypotenuse normal:
    t = thickness

    # Inner vertices:
    #   bottom-left inner: shift right (+x) and up (+y)
    #   bottom-right inner: shift left (-x along hyp normal) and up (+y)
    #   top inner: shift right (+x along hyp normal) and down (-y)

    # More robust: compute inner corners by offsetting each edge inward
    # Edge 0: bottom (y=0), inward normal = (0, +1)
    # Edge 1: left   (x=0), inward normal = (+1, 0)
    # Edge 2: hypotenuse, inward normal = (-nx, -ny)

    # Inner corner at right-angle (intersection of offset bottom & offset left):
    inner_right_angle = (t, t)

    # Inner corner at bottom-right (intersection of offset bottom & offset hypotenuse):
    # Offset bottom: y = t
    # Offset hypotenuse line: original line passes through (base, 0) with normal (nx, ny)
    # Offset line: nx*(x - base) + ny*(y - 0) = t  →  nx*x + ny*y = nx*base + t
    # Intersect with y = t:
    #   nx*x + ny*t = nx*base + t
    #   x = (nx*base + t - ny*t) / nx
    x_br = (nx * base + t - ny * t) / nx
    inner_bottom_right = (x_br, t)

    # Inner corner at top (intersection of offset left & offset hypotenuse):
    # Offset left: x = t
    # Offset hypotenuse: nx*x + ny*y = nx*base + t
    #   nx*t + ny*y = nx*base + t
    #   y = (nx*base + t - nx*t) / ny
    y_top = (nx * base + t - nx * t) / ny
    inner_top = (t, y_top)

    # --- Build the sketch using the Sketch API ---
    # Outer profile (CCW)
    outer = [
        (outer_pts[0][0], outer_

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00980412/gpt_generated.stl")