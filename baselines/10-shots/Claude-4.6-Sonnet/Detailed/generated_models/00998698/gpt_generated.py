
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_w = 0.5
    rect_h = 0.433013
    top_thickness = 0.125
    hex_diameter = 0.5
    hex_radius = hex_diameter / 2
    leg_length = 0.75

    # Corner cut size to create octagon from rectangle
    # Cut right-angle triangles from corners
    cut_size = 0.05

    # Build octagonal profile by cutting corners of rectangle
    # Rectangle centered at origin
    hw = rect_w / 2
    hh = rect_h / 2

    # Create octagonal shape by defining polygon points
    # Start with rectangle corners and cut triangles
    c = cut_size
    points = [
        (-hw + c, -hh),
        ( hw - c, -hh),
        ( hw,     -hh + c),
        ( hw,      hh - c),
        ( hw - c,  hh),
        (-hw + c,  hh),
        (-hw,      hh - c),
        (-hw,     -hh + c),
    ]

    # Create the octagonal top surface
    top = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(top_thickness)
    )

    # Hexagon centers: placed symmetrically on opposite ends along X axis
    # The hexagons sit on the top face (at z = top_thickness)
    # Place them at the left and right ends of the surface
    hex_offset_x = hw - hex_radius * 0.5
    # Actually place them near the ends of the rectangle
    # Center them at x = -(hw - hex_radius) and x = +(hw - hex_radius)
    # But let's place them at the midpoints of the short ends
    # The surface extends from -hw to +hw in X, so place hexagons at ±(hw - hex_radius)
    # For a good fit, place at x = ±(rect_w/2 - hex_radius/2)
    # Let's place them symmetrically: centers at x = -(hw - hex_radius) and x = +(hw - hex_radius)
    
    # Actually, for "opposite ends", place at x = -hw/2 and x = +hw/2 roughly
    # Let's use x = ±(rect_w * 0.35) to keep them within the surface
    hex_cx = rect_w * 0.3

    # Create hexagonal legs extruded downward (inverted desk - legs go down from top surface)
    # The desk is "inverted" so legs protrude downward from the top surface
    
    # Left hexagon leg
    left_leg = (
        cq.Workplane("XY")
        .workplane(offset=top_thickness)
        .center(-hex_cx, 0)
        .polygon(6, hex_diameter)
        .extrude(-leg_length)  # extrude downward
    )

    # Right hexagon leg
    right_leg = (
        cq.Workplane("XY")
        .workplane(offset=top_thickness)
        .center(hex_cx, 0)
        .polygon(6, hex_diameter)
        .extrude(-leg_length)  # extrude downward
    )

    # Combine all parts
    result = top.union(left_leg).union(right_leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998698/gpt_generated.stl")