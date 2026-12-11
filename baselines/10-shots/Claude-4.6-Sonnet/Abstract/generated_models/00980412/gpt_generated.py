
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base = 60       # base of the right-angled triangle (mm)
    height = 130    # height ~ more than twice the base (mm)
    thickness = 8   # wall thickness of the hollow rack (mm)
    depth = 20      # extrusion depth (mm)

    # Outer triangle vertices (right angle at origin)
    # Right angle at bottom-left, base along X, height along Y
    outer_pts = [
        (0, 0),
        (base, 0),
        (0, height),
    ]

    # Compute inset (inner) triangle vertices
    # For a right-angled triangle, we inset each edge by `thickness`
    # Right angle corner: inset along +X and +Y
    inner_x0 = thickness
    inner_y0 = thickness

    # Hypotenuse direction vector (from (base,0) to (0,height))
    hx = 0 - base
    hy = height - 0
    h_len = math.sqrt(hx**2 + hy**2)
    # Inward normal of hypotenuse (pointing toward origin side)
    # Normal to (hx, hy) pointing inward: (hy, -hx) normalized, check sign
    nx = hy / h_len
    ny = -hx / h_len
    # Check: inward normal should point toward origin (negative x, negative y direction from hypotenuse)
    # midpoint of hypotenuse: (base/2, height/2), vector to origin: (-base/2, -height/2)
    # dot with (nx, ny):
    dot = nx * (-base / 2) + ny * (-height / 2)
    if dot < 0:
        nx, ny = -nx, -ny

    # Inset the three corners:
    # Corner at (0, 0) - right angle, inset along +x and +y by thickness
    c0 = (thickness, thickness)

    # Corner at (base, 0) - angle between base (along -X) and hypotenuse
    # Inset along +Y (from base edge) and along inward normal of hypotenuse
    # Use angle bisector approach:
    # Edge1 direction into corner from (0,0): +X => inward normal of base edge = +Y => (0,1)
    # Edge2 direction into corner from (0,height): hypotenuse inward normal = (nx, ny)
    # Bisector of inward normals
    n1 = (0, 1)   # inward normal of bottom edge
    n2 = (nx, ny) # inward normal of hypotenuse
    bis_x = n1[0] + n2[0]
    bis_y = n1[1] + n2[1]
    bis_len = math.sqrt(bis_x**2 + bis_y**2)
    bis_x /= bis_len
    bis_y /= bis_len
    # Scale so that distance to each edge = thickness
    # distance from bisector point to edge = thickness
    # scale factor: thickness / sin(angle between bisector and edge normal)
    sin_a = abs(bis_x * n1[1] - bis_y * n1[0])  # cross product magnitude
    if sin_a < 1e-9:
        sin_a = 1e-9
    scale = thickness / sin_a
    c1 = (base + bis_x * scale, 0 + bis_y * scale)

    # Corner at (0, height) - angle between hypotenuse and vertical edge
    # Inward normal of left edge (x=0) = +X => (1, 0)
    n3 = (1, 0)
    n4 = (nx, ny)
    bis2_x = n3[0] + n4[0]
    bis2_y = n3[1] + n4[1]
    bis2_len = math.sqrt(bis2_x**2

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00980412/gpt_generated.stl")