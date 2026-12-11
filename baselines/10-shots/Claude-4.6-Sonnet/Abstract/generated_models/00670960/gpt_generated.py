
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions (length and width close to each other)
    rect_length = 100.0  # along X
    rect_width = 90.0    # along Y (shorter side)

    # Trapezium parameters
    # Base of trapezium ~ 2/3 of shorter side (rect_width)
    trap_base = (2.0 / 3.0) * rect_width  # ~60mm
    # Angular sides ~ 1/10 of base length
    leg_length = trap_base / 10.0  # ~6mm
    # Base angle ~45 degrees
    base_angle = 45.0
    angle_rad = math.radians(base_angle)
    # Height of trapezium from base angle and leg length
    trap_height = leg_length * math.sin(angle_rad)
    # Horizontal projection of each leg
    leg_horiz = leg_length * math.cos(angle_rad)
    # Top width of trapezium
    trap_top = trap_base - 2.0 * leg_horiz

    # Extrusion thickness
    thickness = 3.0

    # The rectangle is centered at origin in XY plane.
    # Rectangle corners: x in [-rect_length/2, rect_length/2], y in [-rect_width/2, rect_width/2]

    # The trapezium attaches to the shorter edge of the rectangle.
    # Shorter edges are at x = -rect_length/2 and x = +rect_length/2 (they have length rect_width along Y).
    # We'll attach to the right shorter edge at x = +rect_length/2.
    # The trapezium extends outward in +X direction from this edge.

    # Center of the shorter edge is at y=0.
    # Trapezium center is "marginally to the right of center" -> shift slightly in +Y direction.
    # (In context of looking at the right edge, "right" means +Y)
    offset_y = 3.0  # small offset to the right (in +Y)

    # Trapezium base center at (rect_length/2, offset_y)
    # Base runs along Y: from (rect_length/2, offset_y - trap_base/2) to (rect_length/2, offset_y + trap_base/2)
    # Trapezium extends in +X direction
    # Top edge at x = rect_length/2 + trap_height, centered at offset_y
    # Top runs from (rect_length/2 + trap_height, offset_y - trap_top/2) to (rect_length/2 + trap_height, offset_y + trap_top/2)

    # Build the combined polygon vertices (going around counterclockwise):
    # Start from bottom-left of rectangle, go around rectangle, then include trapezium on right edge.

    rl = rect_length / 2.0
    rw = rect_width / 2.0
    tb = trap_base / 2.0
    tt = trap_top / 2.0
    th = trap_height
    oy = offset_y

    # Rectangle vertices (CCW):
    # Bottom-left: (-rl, -rw)
    # Bottom-right: (rl, -rw)
    # Then along right edge going up, we insert the trapezium
    # Right edge goes from (rl, -rw) to (rl, rw)
    # Trapezium base: from (rl, oy - tb) to (rl, oy + tb)
    # So the right edge is split:
    #   (rl, -rw) -> (rl, oy - tb)  [bottom part of right edge]
    #   trapezium base bottom: (rl, oy - tb)
    #   trapezium bottom-right leg to: (rl + th, oy - tt)
    #   trapezium top: (rl + th, oy + tt)
    #   trapezium top-left leg back to: (rl, oy +

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670960/gpt_generated.stl")