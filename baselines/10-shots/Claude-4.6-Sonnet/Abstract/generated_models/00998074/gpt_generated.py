
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    circle_radius = 10.0      # radius of the bulb circle
    rect_width = 6.0          # width of the thin rectangle stem
    rect_height = 42.0        # height ~7x width
    extrude_depth = 4.0       # small extrude depth
    hole_radius = 1.5         # small hole near top of rectangle

    # The circle is centered at origin.
    # The rectangle sits on top of the circle, touching at the top.
    # Rectangle spans x: [-rect_width/2, rect_width/2]
    # Rectangle bottom y = 0 (touching circle at top), top y = rect_height
    # But we want the bottom of the rectangle to touch the circle edge,
    # not be fully merged. So we place the circle center at y=0,
    # and the rectangle starts at y = circle_radius (top of circle).

    # Actually, re-reading: "bottom of rectangle touches the circle but isn't fully merged"
    # Let's place circle center at y=0, rectangle bottom at y = circle_radius
    # so the rectangle sits on top of the circle touching at one point/line.

    # We'll build the profile as a closed wire using line segments and an arc.
    # 
    # Profile outline (going counterclockwise):
    # - Rectangle: bottom-left, bottom-right, top-right, top-left
    # - Circle arc for the bulb below
    #
    # Let's define:
    # rect bottom y = circle_radius (touching top of circle)
    # rect top y = circle_radius + rect_height
    # rect left x = -rect_width/2
    # rect right x = rect_width/2

    r = circle_radius
    rw = rect_width / 2.0
    rect_bottom_y = r
    rect_top_y = r + rect_height

    # The closed profile:
    # Start at bottom-left of rectangle, go up left side, across top, down right side,
    # then arc around the circle back to start.
    # 
    # Points:
    # A = (-rw, rect_bottom_y)  bottom-left of rect
    # B = (-rw, rect_top_y)     top-left of rect
    # C = ( rw, rect_top_y)     top-right of rect
    # D = ( rw, rect_bottom_y)  bottom-right of rect
    # Then arc from D around the circle back to A
    # The arc goes from (rw, r) around the bottom of the circle to (-rw, r)
    # Circle center at (0, 0)
    # 
    # Arc from angle = asin(rw/r) on right side, going clockwise (through bottom) to left side

    angle_right = math.degrees(math.asin(rw / r))  # angle from +x axis... 
    # Actually point D = (rw, r) on circle: angle from center = atan2(r, rw)
    angle_D = math.degrees(math.atan2(rect_bottom_y, rw))   # ~56.3 deg from +x
    angle_A = math.degrees(math.atan2(rect_bottom_y, -rw))  # ~123.7 deg from +x

    # We need the arc to go from D clockwise (through bottom, i.e., through 270 deg) to A
    # In CadQuery, we can use threePointArc with a midpoint at the bottom of circle (0, -r)

    result = (
        cq.Workplane("XY")
        .moveTo(-rw, rect_bottom_y)          # A: bottom-left of rect
        .lineTo(-rw, rect_top_y)             # B: top-left
        .lineTo(rw, rect_top_y)              # C: top-right
        .lineTo(rw, rect_bottom_y)           # D: bottom-right of rect
        .threePointArc((0, -r),

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998074/gpt_generated.stl")