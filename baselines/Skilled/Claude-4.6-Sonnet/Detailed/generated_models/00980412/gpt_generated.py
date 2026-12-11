
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base = 0.037173
    height = 0.759401
    thickness = 0.015931
    wall = 0.002  # wall thickness for hollow triangle

    # Define the outer right-angled triangle vertices
    # Right angle at origin, base along X, height along Y
    outer_pts = [
        (0.0, 0.0),
        (base, 0.0),
        (0.0, height),
    ]

    # Compute inward offsets for the hollow inner triangle
    # The three sides:
    # Side 1: bottom (y=0), inward normal is +Y
    # Side 2: left (x=0), inward normal is +X
    # Side 3: hypotenuse from (base,0) to (0,height), inward normal points toward origin side

    # For a right-angled triangle with right angle at origin:
    # Inset each edge by wall thickness
    # Bottom edge (y=0): inset up by wall
    # Left edge (x=0): inset right by wall
    # Hypotenuse: inset inward

    # Hypotenuse direction: from (base, 0) to (0, height)
    hyp_dx = 0.0 - base
    hyp_dy = height - 0.0
    hyp_len = math.sqrt(hyp_dx**2 + hyp_dy**2)
    # Inward normal of hypotenuse (pointing toward origin)
    hyp_nx = -hyp_dy / hyp_len  # = -height/hyp_len
    hyp_ny = hyp_dx / hyp_len   # = -base/hyp_len  (negative, pointing inward)
    # Actually let's verify: normal to (hyp_dx, hyp_dy) rotated 90° CCW = (-hyp_dy, hyp_dx)
    # That gives (-height/hyp_len, -base/hyp_len) which points toward origin — correct (inward)

    # Inner triangle vertices by intersecting offset lines:
    # Line 1 (bottom, y=0 offset up by wall): y = wall
    # Line 2 (left, x=0 offset right by wall): x = wall
    # Line 3 (hypotenuse offset inward by wall):
    #   Original hypotenuse line: height*x + base*y = base*height
    #   (normal form: (height, base) · (x,y) = base*height, magnitude = hyp_len)
    #   Offset inward by wall: height*x + base*y = base*height - wall*hyp_len

    # Inner vertex at intersection of line1 and line2: (wall, wall)
    inner_v0 = (wall, wall)

    # Inner vertex at intersection of line1 (y=wall) and line3:
    # height*x + base*wall = base*height - wall*hyp_len
    # height*x = base*height - wall*hyp_len - base*wall
    # x = (base*height - wall*hyp_len - base*wall) / height
    inner_v1_x = (base * height - wall * hyp_len - base * wall) / height
    inner_v1 = (inner_v1_x, wall)

    # Inner vertex at intersection of line2 (x=wall) and line3:
    # height*wall + base*y = base*height - wall*hyp_len
    # base*y = base*height - wall*hyp_len - height*wall
    # y = (base*height - wall*hyp_len - height*wall) / base
    inner_v2_y = (base * height - wall * hyp_len - height * wall) / base
    inner_v2 = (wall, inner_v2_y)

    # Build the sketch using the Sketch API
    # We'll create the outer triangle face and subtract the inner triangle

    result = (
        cq.Workplane("

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00980412/gpt_generated.stl")