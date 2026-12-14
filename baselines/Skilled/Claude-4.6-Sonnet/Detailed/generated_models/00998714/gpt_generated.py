
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side = 0.929516          # equilateral triangle side length
    extrude_height = 0.3     # extrusion height
    cutout_diameter = 0.619677  # semicircle cutout diameter
    cutout_radius = cutout_diameter / 2.0  # ~0.3098385

    # --- Equilateral triangle geometry (pointing downwards) ---
    # For a downward-pointing equilateral triangle:
    # The apex is at the bottom, two base vertices at the top.
    # We'll compute vertices so the triangle is centered at origin.
    #
    # Height of equilateral triangle:
    h = side * math.sqrt(3) / 2.0  # ~0.80488

    # Centroid divides the median in 2:1 ratio from vertex
    # Distance from centroid to base (top edge): h/3
    # Distance from centroid to apex (bottom vertex): 2h/3
    centroid_to_top = h / 3.0
    centroid_to_bottom = 2.0 * h / 3.0

    # Vertices of downward-pointing triangle (apex at bottom):
    # Top-left, Top-right, Bottom-apex
    top_left     = (-side / 2.0,  centroid_to_top)
    top_right    = ( side / 2.0,  centroid_to_top)
    bottom_apex  = ( 0.0,        -centroid_to_bottom)

    # --- Build the profile using Sketch API ---
    # We'll use the Fluent API to draw the triangle with a semicircular cutout
    # at the bottom corner (apex).
    #
    # The semicircle is cut from the bottom apex.
    # The semicircle center is at the bottom apex, radius = cutout_radius.
    # The flat side of the semicircle faces upward (into the triangle).
    # We need to integrate this into the wire outline.
    #
    # Strategy:
    # Walk the outline: start from top-left, go to top-right (top edge),
    # then go down the right side toward the bottom apex,
    # but instead of reaching the apex, arc around it with a semicircle,
    # then continue up the left side back to top-left.
    #
    # The semicircle at the apex:
    # The two sides of the triangle meet at the apex at 60 degrees (interior angle).
    # The semicircle cuts into the triangle from the apex.
    # The flat chord of the semicircle is perpendicular to the bisector of the apex angle.
    # For a downward apex, the bisector points straight down (+Y direction from apex).
    # The flat chord is horizontal, centered at the apex.
    #
    # Points where the semicircle meets the triangle sides:
    # The chord endpoints are at apex + (-cutout_radius, 0) and apex + (+cutout_radius, 0)
    # The arc goes downward (away from triangle interior), center at apex.

    cx, cy = bottom_apex  # (0, -centroid_to_bottom)

    # Chord endpoints (left and right of apex, at the same y as apex)
    arc_left  = (cx - cutout_radius, cy)
    arc_right = (cx + cutout_radius, cy)

    # Midpoint of the arc (bottom of semicircle, pointing downward away from triangle)
    arc_mid   = (cx, cy - cutout_radius)

    # Build the 2D wire:
    # top_left -> top_right -> arc_right -> [arc through arc_mid] -> arc_left -> top_left
    result = (
        cq.Workplane("XY")
        .moveTo(*top_left)
        .lineTo(*top_right)
        .lineTo(*arc_right)
        .threePointArc(arc_mid, arc_left)
        .lineTo(*top_left)
        .close()
        .extrude(extrude_height)

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998714/gpt_generated.stl")