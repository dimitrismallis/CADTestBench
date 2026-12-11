
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_w = 0.5
    rect_h = 0.433013
    slab_thickness = 0.125
    hex_diameter = 0.5
    hex_radius = hex_diameter / 2.0
    leg_length = 0.75

    # Corner cut size: small right-angle triangles
    # We'll cut isoceles right triangles from each corner
    # Choose cut size so the octagon looks proportional
    cut = min(rect_w, rect_h) * 0.15  # ~15% of shorter side

    # --- Build the octagonal profile ---
    # Start from bottom-left corner and go clockwise
    # Rectangle corners: (-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)
    hw = rect_w / 2.0
    hh = rect_h / 2.0

    # Octagon vertices (cutting corners of rectangle)
    pts = [
        (-hw + cut, -hh),
        ( hw - cut, -hh),
        ( hw,       -hh + cut),
        ( hw,        hh - cut),
        ( hw - cut,  hh),
        (-hw + cut,  hh),
        (-hw,        hh - cut),
        (-hw,       -hh + cut),
    ]

    # Build the octagonal slab
    slab = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(pts[5][0], pts[5][1])
        .lineTo(pts[6][0], pts[6][1])
        .lineTo(pts[7][0], pts[7][1])
        .close()
        .extrude(slab_thickness)
    )

    # --- Hexagonal legs ---
    # The slab top face is at Z = slab_thickness
    # Place hexagons symmetrically on opposite ends along X axis
    # Hex centers at (+/- offset, 0, slab_thickness)
    # Offset: place hex centers near the ends of the rectangle
    hex_offset_x = rect_w / 2.0 - hex_radius * 0.5

    # Hexagon flat-to-flat radius for a "pointy-top" hex
    # For a regular hexagon with circumradius R, flat-to-flat = R * sqrt(3)/2 * 2 = R*sqrt(3)
    # We want diameter = 0.5, so circumradius = 0.25
    # Use polygon with 6 sides, diameter = 0.5 (circumradius = 0.25)

    # Leg 1: positive X side, extruding upward (away from slab top = +Z direction)
    # Since the desk is "inverted", legs protrude outward from the top face
    leg1 = (
        cq.Workplane("XY")
        .workplane(offset=slab_thickness)
        .center(hex_offset_x, 0)
        .polygon(6, hex_diameter)
        .extrude(leg_length)
    )

    # Leg 2: negative X side
    leg2 = (
        cq.Workplane("XY")
        .workplane(offset=slab_thickness)
        .center(-hex_offset_x, 0)
        .polygon(6, hex_diameter)
        .extrude(leg_length)
    )

    # --- Combine all parts ---
    final_result = slab.union(leg1).union(leg2)

    return final_result

final_result = create

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998698/gpt_generated.stl")