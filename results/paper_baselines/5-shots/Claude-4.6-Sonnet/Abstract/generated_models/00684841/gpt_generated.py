
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 40.0      # Outer radius of the sector
    inner_radius = 28.0      # Inner radius (slightly smaller for the cutout)
    height = 15.0            # Extrusion height
    angle_deg = 60.0         # Sector angle in degrees
    angle_rad = math.radians(angle_deg)

    # --- Step 1: Create the outer solid sector ---
    # Build the sector profile as a closed wire:
    # Origin -> arc on outer circle -> back to origin
    half_angle = angle_deg / 2.0

    # Points for the outer sector (centered on X-axis, spanning ±half_angle)
    p_origin = (0.0, 0.0)
    p_arc_start = (
        outer_radius * math.cos(math.radians(-half_angle)),
        outer_radius * math.sin(math.radians(-half_angle))
    )
    p_arc_end = (
        outer_radius * math.cos(math.radians(half_angle)),
        outer_radius * math.sin(math.radians(half_angle))
    )

    # Create the outer sector by drawing lines and an arc
    outer_sector = (
        cq.Workplane("XY")
        .moveTo(*p_origin)
        .lineTo(*p_arc_start)
        .threePointArc(
            (outer_radius, 0),   # midpoint of arc (on the X-axis)
            p_arc_end
        )
        .close()
        .extrude(height)
    )

    # --- Step 2: Create the inner cutout sector ---
    # Slightly smaller radius to hollow out the inside
    p_arc_start_inner = (
        inner_radius * math.cos(math.radians(-half_angle)),
        inner_radius * math.sin(math.radians(-half_angle))
    )
    p_arc_end_inner = (
        inner_radius * math.cos(math.radians(half_angle)),
        inner_radius * math.sin(math.radians(half_angle))
    )

    # Place the inner cutout sketch on the top face of the extruded solid
    inner_cutout = (
        cq.Workplane("XY")
        .workplane(offset=height)   # top face of the solid
        .moveTo(*p_origin)
        .lineTo(*p_arc_start_inner)
        .threePointArc(
            (inner_radius, 0),       # midpoint of inner arc
            p_arc_end_inner
        )
        .close()
        .workplane()
        .extrude(height, combine=False)   # create the cutter solid
    )

    # --- Step 3: Subtract the inner sector from the outer solid ---
    result = outer_sector.cut(inner_cutout)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00684841/gpt_generated.stl")