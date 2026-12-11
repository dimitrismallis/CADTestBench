
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    R_outer = 0.18
    # "marginally smaller" inner radius: choose a small delta to create a thin wall
    wall = 0.002
    R_inner = R_outer - wall

    # Minor sector angle (not specified). Use a small/minor sector.
    sector_angle_deg = 30.0
    half_ang = math.radians(sector_angle_deg / 2.0)

    # Sweep path rectangle on XY
    rect_w = 0.0075
    rect_h = 0.750037
    rect_center = (-0.00375, 0.0)

    # Final transform
    final_translate = (0.180047, -0.375015, 0.0)

    # --- Helper: build a sector wire on the XZ plane (2D in XZ) ---
    # Sector centered at origin, symmetric about +X axis in XZ plane.
    def sector_wire_xz(radius: float) -> cq.Workplane:
        p1 = (radius * math.cos(-half_ang), radius * math.sin(-half_ang))
        p2 = (radius * math.cos(half_ang), radius * math.sin(half_ang))
        # Workplane is "XZ": its 2D coordinates are (X, Z)
        return (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(p1[0], p1[1])
            .radiusArc(p2, radius)
            .close()
        )

    # --- Path: rectangle wire on XY, centered at (-0.00375, 0) ---
    path = (
        cq.Workplane("XY")
        .center(rect_center[0], rect_center[1])
        .rect(rect_w, rect_h)
        .wire()
    )

    # --- Outer sweep: sector swept along rectangular path ---
    outer = sector_wire_xz(R_outer).sweep(path, makeSolid=True, isFrenet=True)

    # --- Inner cut: slightly smaller sector, swept along same path, then cut ---
    inner = sector_wire_xz(R_inner).sweep(path, makeSolid=True, isFrenet=True)

    hollow_sector = outer.cut(inner)

    # --- Final positioning: translate then rotate 180° about Z ---
    final_result = (
        hollow_sector
        .translate(final_translate)
        .rotate((0, 0, 0), (0, 0, 1), 180)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00684841/gpt_generated.stl")