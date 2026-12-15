
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Book dimensions
    page_width = 60      # width of each page (half-book)
    page_height = 80     # height of the book (depth of extrusion)
    page_thickness = 4   # thickness of each page/cover
    angle_deg = 30       # angle each page makes with horizontal (opening angle)

    angle_rad = math.radians(angle_deg)

    # We'll build the cross-section profile in the XZ plane (extruded along Y)
    # The spine is at the origin (bottom center)
    # Left page goes up-left, right page goes up-right, both at 'angle_deg' from horizontal

    # Right page: starts at origin, goes along direction (cos(angle), sin(angle))
    # Left page: starts at origin, goes along direction (-cos(angle), sin(angle))

    dx = page_width * math.cos(angle_rad)
    dz = page_width * math.sin(angle_rad)

    # Thickness offset perpendicular to each page surface
    # Perpendicular to right page direction (cos, sin) is (-sin, cos)
    perp_x = math.sin(angle_rad)
    perp_z = math.cos(angle_rad)

    # Right page corners (outer face offset by thickness)
    # Inner surface: spine(0,0) -> tip(dx, dz)
    # Outer surface: spine(0,0) + thickness*perp -> tip(dx,dz) + thickness*perp
    # But we want the spine edge to be shared (single edge), so both pages meet at origin

    # Right page polygon (4 points, CCW in XZ):
    r_inner_spine = (0, 0)
    r_inner_tip   = (dx, dz)
    r_outer_tip   = (dx - perp_x * page_thickness, dz + perp_z * page_thickness)
    r_outer_spine = (-perp_x * page_thickness, perp_z * page_thickness)

    # Left page polygon (mirror of right):
    l_inner_spine = (0, 0)
    l_inner_tip   = (-dx, dz)
    l_outer_tip   = (-dx + perp_x * page_thickness, dz + perp_z * page_thickness)
    l_outer_spine = (perp_x * page_thickness, perp_z * page_thickness)

    # Build the combined profile as a single closed polygon
    # Go around: right outer spine -> right outer tip -> right inner tip ->
    #            spine (shared) -> left inner tip -> left outer tip -> left outer spine -> close
    # The two pages share the spine edge at the bottom

    pts = [
        r_outer_spine,   # top of spine, right side
        r_outer_tip,     # outer right tip top
        r_inner_tip,     # inner right tip
        r_inner_spine,   # spine bottom (shared point)
        l_inner_tip,     # inner left tip
        l_outer_tip,     # outer left tip top
        l_outer_spine,   # top of spine, left side
    ]

    # Create the profile on XZ plane (use YZ plane so extrusion goes along Y... 
    # actually let's use XZ plane with extrusion along Y)
    # CadQuery: workplane XZ, extrude in Y direction

    profile = cq.Workplane("XZ")
    profile = profile.polyline(pts).close()
    result = profile.extrude(page_height)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681053/gpt_generated.stl")