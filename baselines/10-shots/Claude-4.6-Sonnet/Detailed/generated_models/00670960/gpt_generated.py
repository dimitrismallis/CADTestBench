
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.75        # along X
    rect_width = 0.605769     # along Y
    extrude_height = 0.018035

    # Trapezium dimensions
    trap_base = 0.375         # bottom base length
    leg_length = 0.028846     # angular side length
    base_angle_deg = 45.0     # base angle in degrees
    base_angle_rad = math.radians(base_angle_deg)

    # The top base of the trapezium
    # horizontal projection of each leg = leg_length * cos(45) 
    leg_horiz = leg_length * math.cos(base_angle_rad)
    leg_vert  = leg_length * math.sin(base_angle_rad)
    trap_top = trap_base - 2 * leg_horiz  # top base length

    # The trapezium is attached to the shorter edge of the rectangle.
    # The shorter edge is along Y (width = 0.605769), at x = -rect_length/2 (left edge)
    # or x = +rect_length/2 (right edge). We'll attach to the right edge (x = rect_length/2).
    # The center of the trapezium is slightly to the right of the center of the shorter edge.
    # "Slightly to the right" means offset in +Y direction from center of the shorter edge.
    # The shorter edge center is at (rect_length/2, 0).
    # We'll place the trapezium center slightly offset in Y.

    # Let's define the trapezium base center offset along Y
    # "slightly to the right of center" - interpret as small positive Y offset
    y_offset = 0.02  # small offset

    # Trapezium base center position (on the right edge of rectangle)
    # Base of trapezium at x = rect_length/2, centered at y = y_offset
    trap_base_cx = rect_length / 2
    trap_base_cy = y_offset

    # Trapezium vertices (base at x = rect_length/2, extending in +X direction)
    # Base: bottom-left and bottom-right of trapezium base
    b_left  = (trap_base_cx,                    trap_base_cy - trap_base / 2)
    b_right = (trap_base_cx,                    trap_base_cy + trap_base / 2)
    # Top vertices (inward by leg_horiz, narrowed)
    t_right = (trap_base_cx + leg_horiz,        trap_base_cy + trap_top / 2)
    t_left  = (trap_base_cx + leg_horiz,        trap_base_cy - trap_top / 2)

    # Rectangle vertices (centered at origin)
    rx = rect_length / 2
    ry = rect_width / 2
    r_bl = (-rx, -ry)
    r_br = (-rx,  ry)
    r_tr = ( rx,  ry)
    r_tl = ( rx, -ry)

    # Combined polygon: rectangle + trapezium attached to right edge
    # We go around the rectangle, and when we reach the right edge, 
    # we insert the trapezium vertices.
    # Rectangle right edge goes from (rx, ry) down to (rx, -ry).
    # Trapezium base goes from b_right (top of base) to b_left (bottom of base),
    # with apex vertices t_right and t_left in between.

    # Full polygon (counterclockwise):
    # Start at bottom-left of rectangle, go counterclockwise
    pts = [
        r_bl,   # (-rx, -ry)
        r_br,   # (-rx,  ry)
        r_tr,   # ( rx,  ry)  -- top of right edge
        # Now insert trapezium going outward
        (trap_base_cx, trap_base_cy + trap_base / 2),   

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670960/gpt_generated.stl")