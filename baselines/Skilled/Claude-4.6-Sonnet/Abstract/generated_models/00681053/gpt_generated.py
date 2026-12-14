
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Book parameters
    page_width = 80.0      # width of each page (half-book)
    page_height = 120.0    # height of the book (spine direction)
    page_thickness = 6.0   # thickness of each page block
    spine_angle = 140.0    # obtuse angle between the two pages (degrees)

    # Half-angle from the spine (vertical) to each page
    half_angle = (180.0 - spine_angle) / 2.0  # angle each page makes with vertical
    half_angle_rad = math.radians(half_angle)

    # The two pages meet at the spine edge (origin).
    # Each page lies in a plane rotated outward from the spine.
    # We'll build the cross-section profile in the XZ plane (extruded along Y).

    # Spine is at origin. Pages open outward symmetrically.
    # Left page goes to the left, right page goes to the right.
    # The angle between pages is `spine_angle` (obtuse).

    # Direction vectors for each page surface (top face normal rotated outward)
    # Right page: rotated clockwise from +Z by half_angle
    # Left page:  rotated counter-clockwise from +Z by half_angle

    # Cross-section points (in XZ plane, extruded along Y):
    # Spine point (inner top edge): (0, 0)
    # Right page outer top: page_width in the right-page direction
    # Right page outer bottom: page_thickness below the top surface
    # Left page outer top: page_width in the left-page direction
    # Left page outer bottom: page_thickness below

    # Right page direction (unit vector in XZ plane)
    rx = math.sin(half_angle_rad)
    rz = math.cos(half_angle_rad)

    # Left page direction (mirror of right)
    lx = -rx
    lz = rz

    # Page thickness direction (perpendicular to page, pointing downward/outward)
    # For right page: perpendicular rotated 90° clockwise from page direction
    r_tx = rz
    r_tz = -rx

    # For left page: perpendicular rotated 90° counter-clockwise from page direction
    l_tx = -lz
    l_tz = lx

    # Key points of the cross-section profile:
    # P0: spine top (0, 0)
    # P1: right page outer top
    # P2: right page outer bottom
    # P3: right page inner bottom (back at spine, thickness down)
    # P4: left page inner bottom (back at spine, thickness down)
    # P5: left page outer bottom
    # P6: left page outer top

    P0 = (0.0, 0.0)

    P1 = (rx * page_width, rz * page_width)
    P2 = (P1[0] + r_tx * page_thickness, P1[1] + r_tz * page_thickness)
    P3 = (r_tx * page_thickness, r_tz * page_thickness)

    P4 = (l_tx * page_thickness, l_tz * page_thickness)
    P5 = (P4[0] + lx * page_width, P4[1] + lz * page_width)
    P6 = (lx * page_width, lz * page_width)

    # Build the 2D profile as a closed wire in the XZ plane
    # We'll use the XZ workplane (normal = Y axis) and extrude along Y
    profile = (
        cq.Workplane("XZ")
        .moveTo(P0[0], P0[1])
        .lineTo(P1[0], P1[1])
        .lineTo(P2[0], P2[1])
        .lineTo(P3[0], P3[1])
        .lineTo(P4[0], P4[1])
        .lineTo

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681053/gpt_generated.stl")