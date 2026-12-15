
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    r_large = 30.0   # radius of the large circle (sprocket)
    r_small = 10.0   # radius of the small circle (sprocket)
    
    # Separation between centers approximately equal to the diameter of the larger circle
    center_distance = 2 * r_large  # = 60 mm
    
    extrude_height = 8.0  # thickness of the chain profile
    
    # --- Geometry Calculations ---
    # Place large circle at origin, small circle to the right
    cx_large = 0.0
    cy_large = 0.0
    cx_small = center_distance
    cy_small = 0.0

    # For external tangent lines between two circles of different radii:
    # The tangent lines touch the outside of both circles.
    # For external tangents, the tangent point offsets are:
    #   angle = asin((r_large - r_small) / center_distance)
    # The tangent lines are offset perpendicular to the line connecting centers.

    d = center_distance  # distance between centers
    
    # Angle of the line connecting centers (along X axis here, so 0)
    # For external tangent:
    # sin(alpha) = (r_large - r_small) / d
    alpha = math.asin((r_large - r_small) / d)
    
    # The tangent points on the large circle (top and bottom tangent lines):
    # Top tangent line:
    #   On large circle: angle = pi/2 + alpha  (measured from center of large circle)
    #   On small circle: angle = pi/2 + alpha  (same angle, external tangent)
    # Bottom tangent line:
    #   On large circle: angle = -(pi/2 + alpha)
    #   On small circle: angle = -(pi/2 + alpha)

    angle_large_top    =  math.pi / 2 + alpha
    angle_large_bottom = -(math.pi / 2 + alpha)
    angle_small_top    =  math.pi / 2 + alpha
    angle_small_bottom = -(math.pi / 2 + alpha)

    # Tangent points
    # Top tangent: from large circle to small circle
    lx_top = cx_large + r_large * math.cos(angle_large_top)
    ly_top = cy_large + r_large * math.sin(angle_large_top)

    sx_top = cx_small + r_small * math.cos(angle_small_top)
    sy_top = cy_small + r_small * math.sin(angle_small_top)

    # Bottom tangent: from large circle to small circle
    lx_bot = cx_large + r_large * math.cos(angle_large_bottom)
    ly_bot = cy_large + r_large * math.sin(angle_large_bottom)

    sx_bot = cx_small + r_small * math.cos(angle_small_bottom)
    sy_bot = cy_small + r_small * math.sin(angle_small_bottom)

    # --- Arc angles for the circles ---
    # Large circle arc: from bottom tangent point to top tangent point
    # going around the LEFT side (the side away from the small circle)
    # angle_large_bottom is negative (below x-axis), angle_large_top is above
    # We want the arc on the left (far) side of the large circle

    # For the large circle, the arc goes from bottom tangent point
    # counterclockwise (left side) to top tangent point.
    # In degrees for CadQuery:
    large_arc_start_deg = math.degrees(angle_large_bottom)  # negative angle
    large_arc_end_deg   = math.degrees(angle_large_top)     # positive angle

    # For the small circle, the arc goes from top tangent point
    # clockwise (right side) to bottom tangent point.
    small_arc_start_deg = math

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00037276/gpt_generated.stl")