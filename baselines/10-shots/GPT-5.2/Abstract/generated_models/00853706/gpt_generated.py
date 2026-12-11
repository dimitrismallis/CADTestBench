
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # "Slightly extrude" heights (each one less than the previous)
    h1 = 6.0
    h2 = 4.5
    h3 = 3.2
    h4 = 2.2

    # Across-flats sizes (each smaller than the previous)
    af1 = 40.0
    af2 = 28.0
    af3 = 18.0

    # Triangle size (circumradius)
    tri_r = 8.0

    # Rotations to ensure no vertices align between stacked shapes
    # (hexagon-to-hexagon: rotate by non-30-multiple; triangle: rotate again)
    rot1 = 0.0
    rot2 = 17.0
    rot3 = 41.0
    rot4 = 23.0

    def hex_points(across_flats: float, rot_deg: float):
        # For a regular hexagon: across_flats = 2 * apothem
        apothem = across_flats / 2.0
        R = apothem / math.cos(math.radians(30.0))  # circumradius
        pts = []
        for i in range(6):
            ang = math.radians(rot_deg + i * 60.0)
            pts.append((R * math.cos(ang), R * math.sin(ang)))
        return pts

    def tri_points(radius: float, rot_deg: float):
        pts = []
        for i in range(3):
            ang = math.radians(rot_deg + i * 120.0)
            pts.append((radius * math.cos(ang), radius * math.sin(ang)))
        return pts

    # Base hexagon
    base = (
        cq.Workplane("XY")
        .polyline(hex_points(af1, rot1))
        .close()
        .extrude(h1)
    )

    # Second (smaller) hexagon on top
    hex2 = (
        cq.Workplane("XY")
        .workplane(offset=h1)
        .polyline(hex_points(af2, rot2))
        .close()
        .extrude(h2)
    )

    # Third (smaller) hexagon on top of second
    hex3 = (
        cq.Workplane("XY")
        .workplane(offset=h1 + h2)
        .polyline(hex_points(af3, rot3))
        .close()
        .extrude(h3)
    )

    # Triangle on top of third hexagon
    tri = (
        cq.Workplane("XY")
        .workplane(offset=h1 + h2 + h3)
        .polyline(tri_points(tri_r, rot4))
        .close()
        .extrude(h4)
    )

    final_result = base.union(hex2).union(hex3).union(tri)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00853706/gpt_generated.stl")