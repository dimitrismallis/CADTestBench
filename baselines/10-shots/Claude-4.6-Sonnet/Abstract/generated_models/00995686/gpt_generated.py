
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 20.0
    inner_radius = 15.0
    height = 80.0
    cut_angle = 90.0  # degrees of the sector to remove

    # Create the full hollow cylinder
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Build a sector wedge to cut out from the hollow cylinder
    # The wedge spans 'cut_angle' degrees, large enough to cut through the full radius
    cut_radius = outer_radius + 1.0  # slightly larger than outer radius

    # Convert angle to radians
    angle_rad = math.radians(cut_angle)

    # Define the sector as a 2D polygon (pie slice) then extrude
    # Points: origin, then arc approximated by two edge points and a midpoint
    p0 = (0.0, 0.0)
    p1 = (cut_radius, 0.0)
    # Midpoint of arc at half the cut angle
    p_mid = (
        cut_radius * math.cos(angle_rad / 2),
        cut_radius * math.sin(angle_rad / 2),
    )
    p2 = (
        cut_radius * math.cos(angle_rad),
        cut_radius * math.sin(angle_rad),
    )

    sector_cut = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .threePointArc(p_mid, p2)
        .lineTo(*p0)
        .close()
        .extrude(height)
    )

    # Subtract the sector wedge from the hollow cylinder
    result = hollow_cylinder.cut(sector_cut)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00995686/gpt_generated.stl")