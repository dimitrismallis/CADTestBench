
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define a pentagon-like shape where the top-two edges are each
    # broken into two edges meeting at an obtuse angle very close to 180°.
    #
    # Standard pentagon vertices (flat bottom):
    #   Bottom-left, Bottom-right, Right, Top, Left
    #
    # We'll build a 7-vertex polygon:
    #   - Bottom edge: two vertices (bottom-left, bottom-right)
    #   - Lower-right edge: one vertex (right)
    #   - Upper-right edge (broken into 2): right-top, then a midpoint
    #     slightly "bumped" outward, then top-right
    #   - Upper-left edge (broken into 2): top-left, then a midpoint
    #     slightly "bumped" outward, then left-top
    #   - Lower-left edge: one vertex (left)

    # Pentagon parameters
    R = 40.0  # circumradius
    # Standard pentagon with flat bottom: vertices at angles
    # starting from bottom-left going clockwise, but let's use
    # counter-clockwise with flat bottom orientation.
    # Angles for flat-bottom pentagon (one edge at bottom):
    # offset by 90 + 36 = 126 degrees so bottom edge is horizontal
    # Vertices at angles: 90+36, 90+36+72, ... (CCW)
    # Actually let's just define them explicitly.

    # Pentagon vertices (CCW, flat bottom):
    # angle offset = -90 + 36 = -54 degrees so bottom edge is flat
    angles_deg = [-54 + 72 * i for i in range(5)]
    # This gives: -54, 18, 90, 162, 234
    # Reorder to start from bottom-left going CCW:
    # At -54: bottom-right
    # At 18:  right
    # At 90:  top
    # At 162: left
    # At 234: bottom-left

    def pt(angle_deg, r=R):
        a = math.radians(angle_deg)
        return (r * math.cos(a), r * math.sin(a))

    v_bottom_right = pt(-54)
    v_right        = pt(18)
    v_top          = pt(90)
    v_left         = pt(162)
    v_bottom_left  = pt(234)

    # The two "top" edges of the pentagon are:
    #   Edge A: v_right -> v_top
    #   Edge B: v_top   -> v_left
    #
    # Break each into two sub-edges with a midpoint slightly bumped
    # outward (away from center) to create an obtuse angle ~175°.

    bump = 1.5  # small outward bump in mm (controls how close to 180°)

    def midpoint_bumped(p1, p2, bump_dist):
        """Compute midpoint of p1->p2, then push it outward (away from origin)."""
        mx = (p1[0] + p2[0]) / 2.0
        my = (p1[1] + p2[1]) / 2.0
        # Direction from origin to midpoint
        length = math.sqrt(mx**2 + my**2)
        if length < 1e-9:
            return (mx, my)
        nx = mx / length
        ny = my / length
        return (mx + nx * bump_dist, my + ny * bump_dist)

    mid_A = midpoint_bumped(v_right, v_top, bump)
    mid_B = midpoint_bumped(v_top, v_left, bump)

    # Build the 7-vertex polygon (CCW):
    # bottom-left -> bottom-right -> right -> mid_A -> top -> mid_B -> left -> back
    vertices = [
        v_bottom_left,
        v_bottom_right,
        v_right,
        mid_A,
        v_top,
        mid_B,

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00039777/gpt_generated.stl")