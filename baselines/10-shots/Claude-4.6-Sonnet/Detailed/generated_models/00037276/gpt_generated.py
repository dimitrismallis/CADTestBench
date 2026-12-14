
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    large_diameter = 0.485133
    small_diameter = 0.157385
    large_radius = large_diameter / 2
    small_radius = small_diameter / 2
    total_length = 0.993343
    extrude_width = 0.243343

    # Distance between centers
    # center_distance = total_length - large_radius - small_radius
    center_distance = total_length - large_radius - small_radius

    # Place large circle center at origin, small circle center to the right
    cx_large = 0.0
    cy_large = 0.0
    cx_small = center_distance
    cy_small = 0.0

    # Compute tangent lines between the two circles (external tangents)
    # For external tangents: the tangent line touches both circles on the same side
    # The angle of the line connecting centers
    dx = cx_small - cx_large
    dy = cy_small - cy_large
    d = math.sqrt(dx**2 + dy**2)

    # For external tangent, the offset angle from the center line
    # sin(alpha) = (R - r) / d  for external tangent
    # But for external tangent where both circles are on same side:
    # sin(alpha) = (R - r) / d
    R = large_radius
    r = small_radius

    # External tangent: sin(alpha) = (R - r) / d
    sin_alpha = (R - r) / d
    cos_alpha = math.sqrt(1 - sin_alpha**2)
    alpha = math.asin(sin_alpha)

    # Angle of center-to-center line
    theta = math.atan2(dy, dx)  # = 0 since dy=0

    # Tangent points on large circle (top and bottom)
    # Top tangent point on large circle
    angle_top_large = theta + math.pi/2 - alpha
    tx_large_top = cx_large + R * math.cos(angle_top_large)
    ty_large_top = cy_large + R * math.sin(angle_top_large)

    # Top tangent point on small circle
    angle_top_small = theta + math.pi/2 - alpha
    tx_small_top = cx_small + r * math.cos(angle_top_small)
    ty_small_top = cy_small + r * math.sin(angle_top_small)

    # Bottom tangent point on large circle
    angle_bot_large = theta - math.pi/2 + alpha
    tx_large_bot = cx_large + R * math.cos(angle_bot_large)
    ty_large_bot = cy_large + R * math.sin(angle_bot_large)

    # Bottom tangent point on small circle
    angle_bot_small = theta - math.pi/2 + alpha
    tx_small_bot = cx_small + r * math.cos(angle_bot_small)
    ty_small_bot = cy_small + r * math.sin(angle_bot_small)

    # Build the 2D profile using a wire
    # The shape consists of:
    # 1. Arc on large circle from bottom tangent point to top tangent point (left side, going counterclockwise)
    # 2. Line from top tangent point on large circle to top tangent point on small circle
    # 3. Arc on small circle from top tangent point to bottom tangent point (right side, going clockwise)
    # 4. Line from bottom tangent point on small circle to bottom tangent point on large circle

    # Use CadQuery's 2D wire building
    # We'll use the parametric approach with spline/arc

    # Build using edges
    import cadquery as cq
    from cadquery import Edge, Wire, Face, Solid

    # Create arcs and lines as edges
    # Large circle arc: from bottom to top (going left/counterclockwise = the long way around left side)
    # We need the arc that goes around the LEFT side of the large

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00037276/gpt_generated.stl")