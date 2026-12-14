
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle
    base_width = 60.0
    base_depth = 40.0
    base_height = 5.0

    # Middle rectangle (narrower on left/right only)
    mid_width = 50.0       # narrower in X direction
    mid_depth = 40.0       # same depth as base
    mid_height = 10.0

    # Trapezoid layer parameters
    # The trapezoid is "vertically opposite isosceles" meaning it's wider at top, narrower at bottom
    # Bottom of trapezoid matches slightly longer than mid_width
    trap_bottom_width = 54.0   # slightly longer than mid_width (50)
    trap_top_width = 30.0      # narrower at top (inverted trapezoid feel — wider base on top)
    trap_depth = 40.0          # same depth
    trap_height = 15.0

    # --- Layer 1: Base rectangle extruded ---
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_depth)
        .extrude(base_height)
    )

    # --- Layer 2: Middle rectangle on top of base ---
    mid = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .rect(mid_width, mid_depth)
        .extrude(mid_height)
    )

    # --- Layer 3: Trapezoid on top of middle rectangle ---
    # A vertically opposite isosceles trapezoid:
    # bottom edge = trap_bottom_width (wider, slightly longer than mid_width)
    # top edge    = trap_top_width    (narrower)
    # It's isosceles so left/right sides are symmetric
    trap_z_base = base_height + mid_height

    half_bottom = trap_bottom_width / 2.0
    half_top    = trap_top_width / 2.0
    half_depth  = trap_depth / 2.0

    # Define the trapezoid profile as a closed wire in the XZ plane
    # We'll build it as a 2D profile on the XY plane and extrude in Y
    # Actually, let's build it face by face using a loft or a direct polygon extrude.
    # Easiest: define the 4 corners of the trapezoid cross-section and extrude in Y.

    # Trapezoid cross-section (in XZ plane, extruded along Y):
    # Bottom corners at z=0 (relative): (-half_bottom, 0), (half_bottom, 0)
    # Top corners at z=trap_height:     (-half_top, trap_height), (half_top, trap_height)

    # We'll use a Workplane on the XZ face and extrude along Y
    trap_profile = (
        cq.Workplane(
            cq.Plane(
                origin=(0, -half_depth, trap_z_base),
                xDir=(1, 0, 0),
                normal=(0, -1, 0)   # normal pointing in -Y so extrude goes in +Y
            )
        )
        .moveTo(-half_bottom, 0)
        .lineTo(half_bottom, 0)
        .lineTo(half_top, trap_height)
        .lineTo(-half_top, trap_height)
        .close()
        .extrude(trap_depth)
    )

    # --- Combine all three layers ---
    final_result = base.union(mid).union(trap_profile)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009843/gpt_generated.stl")