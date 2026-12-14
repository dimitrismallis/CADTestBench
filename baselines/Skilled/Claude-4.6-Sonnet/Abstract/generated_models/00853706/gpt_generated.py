
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Hexagon sizes (circumradius)
    hex1_radius = 20.0
    hex2_radius = 14.0
    hex3_radius = 9.0
    tri_radius  = 5.0

    # Extrusion heights (each slightly less than the previous)
    hex1_height = 8.0
    hex2_height = 6.0
    hex3_height = 4.0
    tri_height  = 2.5

    # Rotation offsets so no vertices align between layers
    # A regular hexagon has vertices every 60°, so rotating by 30° offsets them
    # A triangle has vertices every 120°, so rotating by 60° offsets from hex
    hex1_rot = 0.0    # base rotation
    hex2_rot = 30.0   # offset by half a hex segment
    hex3_rot = 0.0    # back to 0 but still offset from hex2
    tri_rot  = 30.0   # triangle rotated so its vertices don't align with hex3

    def hex_points(radius, rotation_deg):
        """Generate 6 points of a regular hexagon with given rotation."""
        points = []
        for i in range(6):
            angle = math.radians(rotation_deg + i * 60)
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            points.append((x, y))
        return points

    def tri_points(radius, rotation_deg):
        """Generate 3 points of an equilateral triangle with given rotation."""
        points = []
        for i in range(3):
            angle = math.radians(rotation_deg + i * 120)
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            points.append((x, y))
        return points

    # --- Build Layer 1: Large Hexagon ---
    pts1 = hex_points(hex1_radius, hex1_rot)
    hex1 = (
        cq.Workplane("XY")
        .moveTo(pts1[0][0], pts1[0][1])
        .polyline(pts1[1:])
        .close()
        .extrude(hex1_height)
    )

    # --- Build Layer 2: Medium Hexagon on top of Layer 1 ---
    z2 = hex1_height
    pts2 = hex_points(hex2_radius, hex2_rot)
    hex2 = (
        cq.Workplane("XY", origin=(0, 0, z2))
        .moveTo(pts2[0][0], pts2[0][1])
        .polyline(pts2[1:])
        .close()
        .extrude(hex2_height)
    )

    # --- Build Layer 3: Small Hexagon on top of Layer 2 ---
    z3 = z2 + hex2_height
    pts3 = hex_points(hex3_radius, hex3_rot)
    hex3 = (
        cq.Workplane("XY", origin=(0, 0, z3))
        .moveTo(pts3[0][0], pts3[0][1])
        .polyline(pts3[1:])
        .close()
        .extrude(hex3_height)
    )

    # --- Build Layer 4: Triangle on top of Layer 3 ---
    z4 = z3 + hex3_height
    pts4 = tri_points(tri_radius, tri_rot)
    tri = (
        cq.Workplane("XY", origin=(0, 0, z4))
        .moveTo(pts4[0][0], pts4[0][1])
        .polyline(pts4[1:])
        .close()
        .extrude(tri_height)
    )

    # --- Combine all layers ---
    final_result = (
        hex1
        

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00853706/gpt_generated.stl")