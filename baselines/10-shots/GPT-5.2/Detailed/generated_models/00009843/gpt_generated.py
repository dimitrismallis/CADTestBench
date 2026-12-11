
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    L1 = 1.40217
    W1 = 0.062517
    H1 = 0.75

    L2 = 1.27174
    W2 = 0.103421
    H2 = 0.75

    # Trapezoid (on top of part 2)
    trap_base = 1.33696                  # bottom width (X direction)
    trap_angle_deg = 72.0                # base angle with the bottom edge
    H3 = 0.75                            # trapezoid "height" in 2D profile (Y direction)
    trap_thickness = 0.75                # extrusion thickness (Z direction)

    # Compute trapezoid top width from base width, height, and angle.
    # For an isosceles trapezoid with base angle theta:
    # inset per side = height / tan(theta)
    theta = math.radians(trap_angle_deg)
    inset = H3 / math.tan(theta)
    trap_top = trap_base - 2.0 * inset

    # Ensure a slightly smaller top width even if numeric issues occur
    if trap_top <= 0:
        trap_top = trap_base * 0.6

    # --- Part 1: base rectangular prism ---
    part1 = cq.Workplane("XY").box(L1, W1, H1, centered=True)

    # --- Part 2: rectangle on top of part 1 ---
    # Placed on top face of part1, extruded upward by H2
    part2 = (
        part1
        .faces(">Z").workplane()
        .rect(L2, W2)
        .extrude(H2)
    )

    # --- Part 3: vertically opposite isosceles trapezoid on top of part 2 ---
    # Create trapezoid in XY (X=width, Y=height), then extrude along +Z.
    # "Vertically opposite" interpreted as larger base at the bottom (toward part2),
    # smaller top at the upper Y edge.
    w_bot = trap_base
    w_top = trap_top
    h = H3

    trapezoid_wire = (
        cq.Workplane("XY")
        .polyline([
            (-w_bot/2.0, 0.0),
            ( w_bot/2.0, 0.0),
            ( w_top/2.0, h),
            (-w_top/2.0, h),
        ])
        .close()
    )

    trapezoid_solid = trapezoid_wire.extrude(trap_thickness)

    # Position trapezoid on top of part2:
    # part1 spans Z: [-H1/2, +H1/2]
    # part2 extrudes upward by H2 from +H1/2 => top is at +H1/2 + H2
    z_top_part2 = (H1 / 2.0) + H2

    # Center trapezoid in X, and center it in Y relative to part2 (optional),
    # but keep it "on top" in Z.
    trapezoid_solid = trapezoid_solid.translate((0.0, 0.0, z_top_part2 + trap_thickness/2.0))

    final_result = part2.union(trapezoid_solid)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009843/gpt_generated.stl")