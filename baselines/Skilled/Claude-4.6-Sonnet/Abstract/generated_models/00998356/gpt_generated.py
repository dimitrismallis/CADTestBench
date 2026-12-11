
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base = 80.0          # base width of the isosceles triangle
    height = 100.0       # full height of the isosceles triangle
    fillet_r = 8.0       # fillet radius for the two bottom corners
    cut_height = 85.0    # height at which we cut off the top corner
    hole_r = 2.5         # radius of the small holes
    hole_margin = 12.0   # distance from corner to hole center
    extrude_depth = 10.0 # extrusion thickness

    # Vertices of the isosceles triangle (centered on X, base on Y=0)
    # Bottom-left, Bottom-right, Top (apex)
    bl = (-base / 2, 0.0)
    br = ( base / 2, 0.0)
    apex = (0.0, height)

    # The cut line is horizontal at y = cut_height
    # Find where the left and right sides of the triangle intersect y = cut_height
    # Left side: from bl to apex
    # Parametric: x = bl[0] + t*(apex[0]-bl[0]), y = bl[1] + t*(apex[1]-bl[1])
    # Solve for y = cut_height:
    t_left = (cut_height - bl[1]) / (apex[1] - bl[1])
    cut_left_x = bl[0] + t_left * (apex[0] - bl[0])

    t_right = (cut_height - br[1]) / (apex[1] - br[1])
    cut_right_x = br[0] + t_right * (apex[0] - br[0])

    cut_left  = (cut_left_x,  cut_height)
    cut_right = (cut_right_x, cut_height)

    # Build the sketch profile using the Sketch API
    # Polygon vertices (counter-clockwise):
    # bottom-left -> bottom-right -> cut-right -> cut-left -> close
    s = (
        cq.Sketch()
        .polygon(
            [
                (bl[0],        bl[1]),
                (br[0],        br[1]),
                (cut_right[0], cut_right[1]),
                (cut_left[0],  cut_left[1]),
            ],
            mode="a"
        )
    )

    # Fillet the two bottom corners (index 0 = bottom-left, index 1 = bottom-right)
    # We select vertices near the bottom corners and apply fillet
    s = (
        s.reset()
        .vertices()
        .filter_by(
            lambda v: v.Y < 1.0  # only the two bottom vertices (y ≈ 0)
        )
        .fillet(fillet_r)
    )

    # --- Hole positions ---
    # Place holes near each of the four corners of the truncated shape.
    # We offset inward from each corner along the bisector direction.

    def offset_toward_centroid(corner, centroid, dist):
        """Move 'dist' from corner toward centroid."""
        cx, cy = corner
        gx, gy = centroid
        dx, dy = gx - cx, gy - cy
        length = math.hypot(dx, dy)
        return (cx + dx / length * dist, cy + dy / length * dist)

    # Approximate centroid of the truncated shape
    pts = [bl, br, cut_right, cut_left]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    centroid = (cx, cy)

    # Hole near bottom-left corner
    h_bl = offset_toward_centroid(bl, centroid, hole_margin)
    # Hole near bottom-right corner
    h_br = offset_toward_centroid(br, centroid, hole_margin)
    # Hole near

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998356/gpt_generated.stl")