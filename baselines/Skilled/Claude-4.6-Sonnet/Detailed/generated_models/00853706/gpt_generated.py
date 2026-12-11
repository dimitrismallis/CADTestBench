
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    hex1_side = 1.15342
    hex1_height = 0.249723

    hex2_side = 0.865066
    hex2_height = 0.199778

    hex3_side = 0.576711
    hex3_height = 0.099889

    # Triangle effective radius (circumradius) from given formula
    tri_radius = 0.228054
    tri_height = 0.079911

    # Rotation offsets to ensure no vertex alignment between layers
    # Hexagon natural vertex every 60°, triangle every 120°
    # Rotate each layer by 30° relative to previous to offset vertices
    hex1_rot = 0       # base rotation
    hex2_rot = 30      # rotated 30° from hex1
    hex3_rot = 0       # rotated back, but 30° from hex2 (effectively 0 from hex1, but 30 from hex2)
    tri_rot  = 15      # triangle rotated 15° from hex3 to avoid alignment

    # Helper: create a regular polygon (hexagon or triangle) as a wire
    def make_polygon(nSides, circumradius, rotation_deg):
        """Return list of (x, y) vertices for a regular polygon."""
        pts = []
        for i in range(nSides):
            angle = math.radians(rotation_deg + i * 360.0 / nSides)
            x = circumradius * math.cos(angle)
            y = circumradius * math.sin(angle)
            pts.append((x, y))
        return pts

    # For a regular hexagon, the circumradius equals the side length
    # For a regular triangle with side s, circumradius = s / sqrt(3)
    # The prompt gives tri_radius directly as ~0.228054

    # --- Layer 1: Hexagon 1 ---
    z0 = 0.0
    hex1_pts = make_polygon(6, hex1_side, hex1_rot)

    # Build hex1 as a closed polygon wire and extrude
    hex1 = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .moveTo(hex1_pts[0][0], hex1_pts[0][1])
        .polyline(hex1_pts[1:])
        .close()
        .extrude(hex1_height)
    )

    # --- Layer 2: Hexagon 2 ---
    z1 = z0 + hex1_height
    hex2_pts = make_polygon(6, hex2_side, hex2_rot)

    hex2 = (
        cq.Workplane("XY")
        .workplane(offset=z1)
        .moveTo(hex2_pts[0][0], hex2_pts[0][1])
        .polyline(hex2_pts[1:])
        .close()
        .extrude(hex2_height)
    )

    # --- Layer 3: Hexagon 3 ---
    z2 = z1 + hex2_height
    hex3_pts = make_polygon(6, hex3_side, hex3_rot)

    hex3 = (
        cq.Workplane("XY")
        .workplane(offset=z2)
        .moveTo(hex3_pts[0][0], hex3_pts[0][1])
        .polyline(hex3_pts[1:])
        .close()
        .extrude(hex3_height)
    )

    # --- Layer 4: Triangle ---
    z3 = z2 + hex3_height
    tri_pts = make_polygon(3, tri_radius, tri_rot)

    tri = (
        cq.Workplane("XY")
        .workplane(offset=z3)
        .moveTo(tri_pts[0][0], tri_pts[0][1])
        .polyline(tri_pts[1:])

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00853706/gpt_generated.stl")