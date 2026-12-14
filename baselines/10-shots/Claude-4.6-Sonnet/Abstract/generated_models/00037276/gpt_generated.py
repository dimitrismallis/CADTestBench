
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define circle radii and centers
    R = 30.0   # large circle radius
    r = 10.0   # small circle radius
    
    # Separation between centers approximately equal to diameter of larger circle
    d = 2 * R  # distance between centers
    
    # Centers
    x1, y1 = 0.0, 0.0      # large circle center
    x2, y2 = d, 0.0         # small circle center
    
    # Compute tangent lines between two circles (external tangents)
    # For external tangent: the tangent line touches both circles on the same side
    # The angle of the line connecting centers
    # For external tangent lines:
    # sin(alpha) = (R - r) / d  (difference of radii for external tangent)
    # alpha is the angle the tangent makes relative to the line of centers
    
    alpha = math.asin((R - r) / d)
    
    # The line of centers is along X-axis
    # Tangent points on large circle (center at origin):
    # Upper tangent: angle = 90 + alpha from positive X (perpendicular + alpha)
    # Lower tangent: angle = -(90 + alpha)
    
    # For external tangents:
    # Tangent point on large circle (upper):
    angle_large_upper = math.pi / 2 + alpha
    angle_large_lower = -(math.pi / 2 + alpha)
    
    # Tangent point on small circle (upper):
    angle_small_upper = math.pi / 2 + alpha
    angle_small_lower = -(math.pi / 2 + alpha)
    
    # Points on large circle
    lx_upper = x1 + R * math.cos(angle_large_upper)
    ly_upper = y1 + R * math.sin(angle_large_upper)
    
    lx_lower = x1 + R * math.cos(angle_large_lower)
    ly_lower = y1 + R * math.sin(angle_large_lower)
    
    # Points on small circle
    sx_upper = x2 + r * math.cos(angle_small_upper)
    sy_upper = y2 + r * math.sin(angle_small_upper)
    
    sx_lower = x2 + r * math.cos(angle_small_lower)
    sy_lower = y2 + r * math.sin(angle_small_lower)
    
    extrude_depth = 8.0  # thickness of the chain profile
    
    # Build the profile using a wire made of arcs and lines
    # The profile consists of:
    # 1. Large arc (left side, going from lower tangent point to upper tangent point, 
    #    the long way around - i.e., the left semicircle portion)
    # 2. Upper tangent line from large circle to small circle
    # 3. Small arc (right side, going from upper tangent point to lower tangent point,
    #    the short way around - right side)
    # 4. Lower tangent line from small circle back to large circle
    
    # We'll use CadQuery's 2D wire building
    # Start at lower tangent point on large circle, go counterclockwise around large circle
    # to upper tangent point, then line to small circle upper, arc around small circle,
    # line back to large circle lower.
    
    # Angles for arc construction (in degrees for CadQuery)
    # Large circle: from angle_large_lower to angle_large_upper going counterclockwise (left side)
    # The arc spans from angle_large_lower to angle_large_upper going through 180 degrees (left side)
    
    # Convert to degrees
    deg_large_lower = math.degrees(angle_large_lower)  # negative angle
    deg_large_upper = math.degrees(angle_large_upper)  # positive angle
    deg_small_upper = math.degrees(angle_small_upper)
    deg

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00037276/gpt_generated.stl")