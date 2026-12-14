
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    length = 1.10769
    width = 0.474725
    height = 0.18989

    cyl_d = 0.5 * length                      # approx half the base length
    cyl_r = cyl_d / 2.0
    cyl_h = width                              # cylinder height equals base width

    conn_xy = cyl_d                            # connector box "same diameter" -> square in XY
    conn_h = cyl_h / 2.0                       # half the cylinder height

    inner_cyl_d = 0.194358
    inner_cyl_r = inner_cyl_d / 2.0
    inner_box_x = inner_cyl_d
    inner_box_y = inner_cyl_d

    # --- Base box (place base on Z=0 with top at +height) ---
    base = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))

    # --- Outer cylinder on top, partially protruding from the base ---
    # Position so that it overhangs in +X direction by about 25% of its diameter
    overhang = 0.25 * cyl_d
    cyl_center_x = (length / 2.0) - cyl_r + overhang
    cyl_center_y = 0.0
    cyl_base_z = height

    outer_cyl = (
        cq.Workplane("XY")
        .center(cyl_center_x, cyl_center_y)
        .circle(cyl_r)
        .extrude(cyl_h)
        .translate((0, 0, cyl_base_z))
    )

    # --- Connector box on top of the cylinder, centrally aligned with cylinder ---
    conn = (
        cq.Workplane("XY")
        .box(conn_xy, conn_xy, conn_h, centered=(True, True, False))
        .translate((cyl_center_x, cyl_center_y, cyl_base_z + cyl_h))
    )

    assembly = base.union(outer_cyl).union(conn)

    # --- Subtractions: inner cylinder + inner box cutting through cylinder/connector ---
    # Inner cylinder runs along +Z through cylinder+connector region
    inner_cyl = (
        cq.Workplane("XY")
        .center(cyl_center_x, cyl_center_y)
        .circle(inner_cyl_r)
        .extrude(cyl_h + conn_h + height + 0.02)  # ensure it cuts fully
        .translate((0, 0, -0.01))
    )

    # Inner box (square) centered to cut through the same region
    inner_box = (
        cq.Workplane("XY")
        .box(inner_box_x, inner_box_y, cyl_h + conn_h + height + 0.02, centered=(True, True, False))
        .translate((cyl_center_x, cyl_center_y, -0.01))
    )

    assembly = assembly.cut(inner_cyl).cut(inner_box)

    # --- Arm: polyline profile extruded along the width of the base ---
    # Points are in an XZ-style profile; we'll sketch on the XZ plane and extrude along Y by base width.
    arm_pts = [
        (0.0, 0.316484),
        (-0.056, 0.483119),
        (length / 2.0, 0.613244),
        (length / 2.0, 0.434708),
    ]

    arm = (
        cq.Workplane("XZ")
        .polyline(arm_pts)
        .close()
        .extrude(width, both=True)  # symmetric about Y=0
    )

    # Position the arm so it attaches near the base/cylinder zone:
    # Put its "bottom" roughly at the base top surface (Z=height) and centered in X similarly to base.
    # Since the profile Z values are absolute-ish, shift so minZ aligns to base top.
    arm_min_z = min(p[1] for p in arm_pts)
    arm = arm.translate((0, 0, height - arm_min_z))

    assembly = assembly.union(arm)

    # --- Rotate and translate entire assembly (as required) ---
    # Since the prompt doesn't specify exact target transform, apply a reasonable alignment:
    # Rotate 90 degrees about X so the "width extrusion" direction can become Z if desired,
    # then translate so the lowest Z sits at Z=0.
    result = assembly.rotate((0, 0, 0), (1, 0, 0), 0)  # change angle here if needed

    # Rebase to Z=0
    bb = result.val().BoundingBox()
    result = result.translate((0, 0, -bb.zmin))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520638/gpt_generated.stl")