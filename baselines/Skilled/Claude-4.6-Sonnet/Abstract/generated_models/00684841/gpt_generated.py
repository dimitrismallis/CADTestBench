
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_radius = 30.0
    inner_radius = 24.0
    height = 10.0
    sector_angle = 60.0  # degrees

    # Convert angle to radians for math
    angle_rad = math.radians(sector_angle)

    # Half-angle so the sector is symmetric about the X axis
    half_angle = sector_angle / 2.0

    # --- Outer sector (solid) ---
    # Build the outer sector profile as a closed wire:
    # Origin -> arc endpoint 1 -> arc -> arc endpoint 2 -> back to origin
    outer_x1 = outer_radius * math.cos(math.radians(-half_angle))
    outer_y1 = outer_radius * math.sin(math.radians(-half_angle))
    outer_x2 = outer_radius * math.cos(math.radians(half_angle))
    outer_y2 = outer_radius * math.sin(math.radians(half_angle))

    # Mid-point of the arc (at angle = 0, i.e. along +X)
    outer_mid_x = outer_radius
    outer_mid_y = 0.0

    outer_sector = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(outer_x1, outer_y1)
        .threePointArc((outer_mid_x, outer_mid_y), (outer_x2, outer_y2))
        .close()
        .extrude(height)
    )

    # --- Inner sector (cut-out) ---
    inner_radius_cut = inner_radius
    inner_x1 = inner_radius_cut * math.cos(math.radians(-half_angle))
    inner_y1 = inner_radius_cut * math.sin(math.radians(-half_angle))
    inner_x2 = inner_radius_cut * math.cos(math.radians(half_angle))
    inner_y2 = inner_radius_cut * math.sin(math.radians(half_angle))

    inner_mid_x = inner_radius_cut
    inner_mid_y = 0.0

    # Place the inner sector sketch on the top face of the outer solid,
    # then cut downward through the full height
    result = (
        outer_sector
        .faces(">Z")
        .workplane()
        .moveTo(0, 0)
        .lineTo(inner_x1, inner_y1)
        .threePointArc((inner_mid_x, inner_mid_y), (inner_x2, inner_y2))
        .close()
        .cutBlind(-height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00684841/gpt_generated.stl")