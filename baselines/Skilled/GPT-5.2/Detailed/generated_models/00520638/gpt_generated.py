
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.10769
    width  = 0.474725
    height = 0.18989

    cyl_d = 0.5 * length
    cyl_r = cyl_d / 2.0
    cyl_h = width

    conn_w = cyl_d          # "same diameter" -> square footprint with side = diameter
    conn_l = cyl_d
    conn_h = 0.5 * cyl_h

    inner_cyl_d = 0.194358
    inner_cyl_r = inner_cyl_d / 2.0
    inner_box_l = inner_cyl_d
    inner_box_w = inner_cyl_d

    # --- Base box (centered on origin) ---
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # --- Main cylinder on top, partially protruding from base ---
    # Place cylinder on top face, then shift in +X so it overhangs the base.
    # Overhang amount chosen so cylinder protrudes but still intersects base.
    overhang_x = 0.30 * cyl_r  # tweakable; ensures partial protrusion
    cyl = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .center(overhang_x, 0)
        .circle(cyl_r)
        .extrude(cyl_h, combine=False)
    )

    # --- Connector box centered on top of cylinder ---
    connector = (
        cyl.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(conn_l, conn_w)
        .extrude(conn_h, combine=False)
    )

    assembly = base.union(cyl).union(connector)

    # --- Subtractive inner cylinder (through cylinder+connector) ---
    # Cut from the top of connector down through the whole stack.
    inner_cyl_cut = (
        assembly.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .circle(inner_cyl_r)
        .extrude(-(cyl_h + conn_h + height + 1.0), combine=False)
    )

    # --- Subtractive inner box (square) through center of cylinder+connector ---
    inner_box_cut = (
        assembly.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(inner_box_l, inner_box_w)
        .extrude(-(cyl_h + conn_h + height + 1.0), combine=False)
    )

    assembly = assembly.cut(inner_cyl_cut).cut(inner_box_cut)

    # --- Arm: polyline profile extruded along width of base ---
    # Points are in XY; extrude along +Z then rotate to align extrusion along Y (width).
    arm_pts = [
        (0.0, 0.316484),
        (-0.056, 0.483119),
        (length / 2.0, 0.613244),
        (length / 2.0, 0.434708),
    ]

    arm = (
        cq.Workplane("XY")
        .moveTo(*arm_pts[0])
        .lineTo(*arm_pts[1])
        .lineTo(*arm_pts[2])
        .lineTo(*arm_pts[3])
        .close()
        .extrude(width, combine=False)  # extrude distance equals base width
        # rotate so the extrusion direction (originally +Z) becomes +Y
        .rotate((0, 0, 0), (1, 0, 0), -90)
    )

    # Position arm relative to base: attach near the top of base and centered in Y
    arm = arm.translate((0, 0, height / 2.0))

    assembly = assembly.union(arm)

    # --- Final rotate/translate (generic alignment) ---
    # Since "as required" is unspecified, apply a reasonable orientation:
    # rotate 90 deg about Z and lift so bottom sits at Z=0.
    final_result = (
        assembly
        .rotate((0, 0, 0), (0, 0, 1), 90)
        .translate((0, 0, height / 2.0))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520638/gpt_generated.stl")