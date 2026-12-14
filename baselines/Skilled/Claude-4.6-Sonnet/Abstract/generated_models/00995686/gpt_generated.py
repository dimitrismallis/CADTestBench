
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_radius = 20.0
    inner_radius = 15.0
    height = 80.0
    cut_angle = 90.0  # degrees of the sector to remove

    # --- Create the full hollow cylinder ---
    outer_cylinder = cq.Workplane("XY").circle(outer_radius).extrude(height)
    inner_cylinder = cq.Workplane("XY").circle(inner_radius).extrude(height)
    hollow_cylinder = outer_cylinder.cut(inner_cylinder)

    # --- Build a wedge/sector solid to cut out ---
    # We'll define the sector cut using a 2D profile (pie slice) and extrude it
    # The sector spans from 0° to cut_angle degrees
    cut_angle_rad = math.radians(cut_angle)

    # Build the pie-slice profile using lineTo and arc
    # Use a radius larger than outer_radius to ensure full cut
    r_cut = outer_radius + 5.0

    x1 = r_cut * math.cos(0)
    y1 = r_cut * math.sin(0)
    x2 = r_cut * math.cos(cut_angle_rad)
    y2 = r_cut * math.sin(cut_angle_rad)

    # Midpoint angle for the arc
    mid_angle_rad = cut_angle_rad / 2.0
    xm = r_cut * math.cos(mid_angle_rad)
    ym = r_cut * math.sin(mid_angle_rad)

    sector = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(x1, y1)
        .threePointArc((xm, ym), (x2, y2))
        .close()
        .extrude(height)
    )

    # --- Cut the sector from the hollow cylinder ---
    result = hollow_cylinder.cut(sector)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00995686/gpt_generated.stl")