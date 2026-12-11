
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    R_outer = 0.18
    R_inner = 0.18 - 0.001  # marginally smaller to create a thin hollow sector
    sector_angle_deg = 30.0  # minor sector (not specified, choose a small/minor angle)

    path_w = 0.0075
    path_h = 0.750037
    path_center = (-0.00375, 0.0)

    # --- Build the sweep path on XY plane: rectangle wire centered at (-0.00375, 0) ---
    path_wire = (
        cq.Workplane("XY")
        .center(path_center[0], path_center[1])
        .rect(path_w, path_h)
        .wire()
        .val()
    )

    # --- Outer minor sector sketch on XZ plane, then sweep along the rectangular path ---
    # Create sector as a closed wire: center -> arc -> back to center
    # On XZ plane, coordinates are (X, Z)
    half = math.radians(sector_angle_deg / 2.0)
    a0 = -half
    a1 = half

    def sector_wire_on_xz(radius: float) -> cq.Wire:
        p0 = (radius * math.cos(a0), radius * math.sin(a0))
        p1 = (radius * math.cos(a1), radius * math.sin(a1))
        return (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(p0[0], p0[1])
            .threePointArc((radius, 0.0), (p1[0], p1[1]))  # arc via +X extreme
            .close()
            .wire()
            .val()
        )

    outer_wire = sector_wire_on_xz(R_outer)

    outer_solid = (
        cq.Workplane("XZ")
        .add(outer_wire)
        .sweep(path_wire, multisection=False, isFrenet=True)
    )

    # --- Inner (slightly smaller) sector, used to cut through the swept solid ---
    inner_wire = sector_wire_on_xz(R_inner)

    # Use the same sweep to create a cutter, then subtract to hollow it
    inner_cutter = (
        cq.Workplane("XZ")
        .add(inner_wire)
        .sweep(path_wire, multisection=False, isFrenet=True)
    )

    result = outer_solid.cut(inner_cutter)

    # --- Final transform: translate then rotate 180 deg about Z-axis ---
    result = (
        result
        .translate((0.180047, -0.375015, 0.0))
        .rotate((0, 0, 0), (0, 0, 1), 180)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00684841/gpt_generated.stl")