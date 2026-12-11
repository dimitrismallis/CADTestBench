
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base = 0.037173
    height = 0.759401
    thickness = 0.015931
    wall = 0.003  # wall thickness for hollow triangle

    # Define the outer right-angled triangle vertices
    # Right angle at origin, base along X, height along Y
    outer_pts = [
        (0, 0),
        (base, 0),
        (0, height),
    ]

    # Compute inset (inner) triangle for hollow effect
    # The right angle is at (0,0), so we inset along +X and +Y for that corner
    # For the hypotenuse, we need to inset inward

    # Direction vectors for each edge (inward normals):
    # Edge 1: bottom (from (0,0) to (base,0)) - inward normal is (0,1)
    # Edge 2: left (from (0,height) to (0,0)) - inward normal is (1,0)
    # Edge 3: hypotenuse (from (base,0) to (0,height))
    #   direction: (-base, height), length = sqrt(base^2 + height^2)
    #   inward normal (pointing left/inward): (height, base) / length

    hyp_len = math.sqrt(base**2 + height**2)
    # Inward normal of hypotenuse
    nx = height / hyp_len
    ny = base / hyp_len

    w = wall

    # Inner triangle vertices by offsetting each edge inward by wall thickness
    # Intersection of:
    # Bottom edge offset: y = w
    # Left edge offset: x = w
    # Hypotenuse offset: nx*x + ny*y = nx*base + ny*0 - w  (offset inward)
    # Actually: hypotenuse line: height*x + base*y = base*height (passing through (base,0) and (0,height))
    # Normalized: (height/hyp_len)*x + (base/hyp_len)*y = base*height/hyp_len
    # Inset: (height/hyp_len)*x + (base/hyp_len)*y = base*height/hyp_len - w

    # Inner corner at right angle: (w, w)
    inner_right_angle = (w, w)

    # Inner corner at base end (base, 0):
    # Intersection of bottom offset (y=w) and hypotenuse offset
    # nx*x + ny*w = nx*base - w  => nx*x = nx*base - w - ny*w => x = base - w/nx - ny*w/nx
    # Wait, let me redo: hypotenuse inset line: nx*x + ny*y = D - w
    # where D = nx*base + ny*0 = nx*base
    D = nx * base
    # At y = w: nx*x = D - w - ny*w => x = (D - w*(1+ny)) / nx
    x_base_inner = (D - w * (1 + ny)) / nx
    inner_base_end = (x_base_inner, w)

    # Inner corner at height end (0, height):
    # Intersection of left offset (x=w) and hypotenuse offset
    # nx*w + ny*y = D - w => ny*y = D - w - nx*w => y = (D - w*(1+nx)) / ny
    y_height_inner = (D - w * (1 + nx)) / ny
    inner_height_end = (w, y_height_inner)

    # Build the hollow triangle as outer polygon minus inner polygon
    outer_wire = (
        cq.Workplane("XY")
        .polyline(outer_pts)
        .close()
    )

    inner_pts = [inner_right_angle, inner_base_end, inner_height_end]

    # Create the shape using face with holes approach
    result = (
        cq.

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00980412/gpt_generated.stl")