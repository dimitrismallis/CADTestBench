
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.10769
    width  = 0.474725
    height = 0.18989

    cyl_diameter = length / 2.0          # ~0.553845
    cyl_radius   = cyl_diameter / 2.0   # ~0.276923
    cyl_height   = width                 # 0.474725

    conn_diameter = cyl_diameter
    conn_radius   = cyl_radius
    conn_height   = cyl_height / 2.0    # ~0.237363

    inner_cyl_diameter = 0.194358
    inner_cyl_radius   = inner_cyl_diameter / 2.0

    inner_box_side = inner_cyl_diameter  # square cross-section

    # Cylinder X position: partially protruding from base
    # Place cylinder center at x=0 (center of base), y offset so it protrudes
    cyl_x = 0.0
    cyl_y = 0.0  # centered on base in Y

    # --- Base Box ---
    base = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))
    )

    # --- Cylinder on top of base ---
    # Cylinder sits on top of base (z = height), centered at (cyl_x, cyl_y)
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=height)
        .center(cyl_x, cyl_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Connector box on top of cylinder ---
    conn_z = height + cyl_height
    connector = (
        cq.Workplane("XY")
        .workplane(offset=conn_z)
        .center(cyl_x, cyl_y)
        .circle(conn_radius)
        .extrude(conn_height)
    )

    # --- Union base + cylinder + connector ---
    assembly = base.union(cylinder).union(connector)

    # --- Inner cylinder (subtract) ---
    # Goes through cylinder and connector, centered at (cyl_x, cyl_y)
    inner_cyl_total_height = cyl_height + conn_height + height + 1.0  # extra to ensure full cut
    inner_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=-0.5)
        .center(cyl_x, cyl_y)
        .circle(inner_cyl_radius)
        .extrude(inner_cyl_total_height)
    )

    assembly = assembly.cut(inner_cylinder)

    # --- Inner box (subtract) ---
    # Square cross-section cut through center of cylinder and connector
    inner_box = (
        cq.Workplane("XY")
        .workplane(offset=-0.5)
        .center(cyl_x, cyl_y)
        .rect(inner_box_side, inner_box_side)
        .extrude(inner_cyl_total_height)
    )

    assembly = assembly.cut(inner_box)

    # --- Arm ---
    # Polyline points in XZ plane (arm extends in Y direction = width of base)
    # Points: [(0, 0.316484), (-0.056, 0.483119), (length/2, 0.613244), (length/2, 0.434708)]
    # These are (x, z) coordinates; we close the shape back to start
    arm_pts = [
        (0.0,          0.316484),
        (-0.056,       0.483119),
        (length / 2.0, 0.613244),
        (length / 2.0, 0.434708),
    ]

    # Build the arm profile on the XZ plane, extrude along Y (width)
    arm

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520638/gpt_generated.stl")