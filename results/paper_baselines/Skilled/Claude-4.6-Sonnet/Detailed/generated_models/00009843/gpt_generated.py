
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Part 1: Base rectangle
    rect1_length = 1.40217
    rect1_width  = 0.062517
    rect1_height = 0.75

    # Part 2: Middle rectangle (narrower in width, shorter in length)
    rect2_length = 1.27174
    rect2_width  = 0.103421
    rect2_height = 0.75

    # Part 3: Trapezoid (isosceles, vertically opposite = wider at bottom, narrower at top)
    trap_base_width = 1.33696   # bottom width of trapezoid
    trap_height     = 0.75
    trap_angle_deg  = 72.0      # angle at base corners

    # Compute top width of trapezoid from angle and height
    # tan(angle) = height / ((base - top) / 2)
    # => (base - top) / 2 = height / tan(angle)
    # => top = base - 2 * height / tan(angle)
    trap_angle_rad = math.radians(trap_angle_deg)
    trap_top_width = trap_base_width - 2.0 * (trap_height / math.tan(trap_angle_rad))

    # --- Build Part 1: Base extruded rectangle ---
    # Centered on XY origin, extruded upward in Z
    part1 = (
        cq.Workplane("XY")
        .rect(rect1_length, rect1_width)
        .extrude(rect1_height)
    )

    # --- Build Part 2: Middle rectangle on top of Part 1 ---
    # Centered in X, centered in Y (rect2 is wider in Y than rect1 but shorter in X)
    z_offset_2 = rect1_height  # sits on top of part1
    part2 = (
        cq.Workplane("XY", origin=(0, 0, z_offset_2))
        .rect(rect2_length, rect2_width)
        .extrude(rect2_height)
    )

    # --- Build Part 3: Isosceles trapezoid on top of Part 2 ---
    # "Vertically opposite" means the trapezoid is oriented with the wider base at the bottom
    # and narrower top — standard isosceles trapezoid extruded upward.
    # The trapezoid profile lies in the XY plane (length direction = X, width direction = Y).
    # Base (bottom) = trap_base_width in X, top = trap_top_width in X
    # Height of the profile = trap_height in Z (extruded)
    # The trapezoid cross-section is in the XZ plane conceptually, but we build it
    # as a 2D profile in the workplane and extrude along Z.
    #
    # Actually, re-reading: the trapezoid sits on top of rect2 and its "width" (Y dimension)
    # is slightly longer than rect2's width. The trapezoid tapers in the X (length) direction.
    # We'll build the trapezoid profile in the XY plane and extrude in Z.
    #
    # Trapezoid vertices (centered at origin in XY):
    # Bottom edge (wider): from (-trap_base_width/2, -trap_width_y/2) to (trap_base_width/2, -trap_width_y/2)
    # Top edge (narrower): from (-trap_top_width/2,  trap_width_y/2)  to (trap_top_width/2,  trap_width_y/2)
    #
    # But wait — the prompt says the trapezoid's "width" (Y) is slightly longer than rect2's width.
    # The angle of 72° applies to the slanted sides in the X direction.
    # The Y dimension of the trapezoid should be slightly larger than rect2_width.
    trap_width_y = rect2_width * 1.15  

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009843/gpt_generated.stl")