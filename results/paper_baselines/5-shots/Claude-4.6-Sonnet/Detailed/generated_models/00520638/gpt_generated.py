
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base dimensions
    length = 1.10769
    width = 0.474725
    height = 0.18989

    # Cylinder dimensions
    cyl_diameter = length / 2
    cyl_radius = cyl_diameter / 2
    cyl_height = width  # height equal to width of base

    # Connector box dimensions
    conn_diameter = cyl_diameter
    conn_height = cyl_height / 2

    # Inner cylinder dimensions
    inner_cyl_diameter = 0.194358
    inner_cyl_radius = inner_cyl_diameter / 2

    # Inner box dimensions (same as inner cylinder diameter)
    inner_box_size = inner_cyl_diameter

    # --- Base Box ---
    base = (
        cq.Workplane("XY")
        .box(length, width, height, centered=[True, True, False])
    )

    # --- Cylinder ---
    # Positioned so it partially protrudes from the base
    # Center the cylinder at x=0, y=0, starting at z=0 (partially inside base)
    cyl_z_start = height / 2  # partially protrudes: starts at mid-height of base
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=cyl_z_start)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Connector Box ---
    # Same diameter as cylinder, half the height, on top of cylinder
    conn_z_start = cyl_z_start + cyl_height
    connector = (
        cq.Workplane("XY")
        .workplane(offset=conn_z_start)
        .rect(conn_diameter, conn_diameter)
        .extrude(conn_height)
    )

    # --- Union base, cylinder, connector ---
    assembly = base.union(cylinder).union(connector)

    # --- Inner Cylinder (subtract) ---
    # Through the center of cylinder and connector, along Z axis
    inner_cyl_z = cyl_z_start
    inner_cyl_total_height = cyl_height + conn_height + 1.0  # ensure full cut
    inner_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=inner_cyl_z - 0.5)
        .circle(inner_cyl_radius)
        .extrude(inner_cyl_total_height + 1.0)
    )

    # --- Inner Box (subtract) ---
    # Same size as inner cylinder diameter, cuts through center
    inner_box = (
        cq.Workplane("XY")
        .workplane(offset=inner_cyl_z - 0.5)
        .rect(inner_box_size, inner_box_size)
        .extrude(inner_cyl_total_height + 1.0)
    )

    # Subtract inner shapes
    assembly = assembly.cut(inner_cylinder).cut(inner_box)

    # --- Arm ---
    # Polyline points: [(0, 0.316484), (-0.056, 0.483119), (length/2, 0.613244), (length/2, 0.434708)]
    # This is a 2D profile in XY plane, extruded along Z (width of base)
    arm_pts = [
        (0, 0.316484),
        (-0.056, 0.483119),
        (length / 2, 0.613244),
        (length / 2, 0.434708),
    ]

    # Close the polyline to form a closed profile
    # We need a closed shape: connect last point back to first
    arm_profile = (
        cq.Workplane("XZ")
        .polyline(arm_pts)
        .close()
        .extrude(width)
    )

    # Center the arm extrusion along Y (it extrudes from 0 to

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520638/gpt_generated.stl")