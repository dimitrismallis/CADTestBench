
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    d = 30.0                 # cylinder diameter
    r = d / 2.0
    h = 2.0 * d              # height is twice diameter

    # Slice definition:
    # Remove 1/3 of the cylinder by cutting with an angled plane.
    # For a cylinder, a plane through the axis removes a fraction equal to the
    # corresponding angular sector. 1/3 material => 120 degrees sector.
    remove_fraction = 1.0 / 3.0
    sector_angle_deg = 360.0 * remove_fraction  # 120 deg

    # Angle of the slicing plane around Z (i.e., "at an angle" in plan view)
    slice_plane_angle_deg = 35.0

    # --- Base solid: cylinder centered on origin ---
    cyl = cq.Workplane("XY").cylinder(h, r)

    # --- Build a large wedge-shaped cutter (an extruded sector) ---
    # Create a 2D sector (wedge) in XY and extrude it taller than the cylinder,
    # then rotate it about Z to make the slice "at an angle".
    cutter_radius = r * 3.0
    cutter_height = h * 2.0

    # Sector centered at origin, spanning [0, sector_angle_deg]
    a0 = 0.0
    a1 = math.radians(sector_angle_deg)
    p0 = (0.0, 0.0)
    p1 = (cutter_radius * math.cos(a0), cutter_radius * math.sin(a0))
    p2 = (cutter_radius * math.cos(a1), cutter_radius * math.sin(a1))

    cutter = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .radiusArc(p2, cutter_radius)  # arc of constant radius back to p2
        .close()
        .extrude(cutter_height, centered=True)
        .rotate((0, 0, 0), (0, 0, 1), slice_plane_angle_deg)
    )

    # --- Subtract 1/3 of the cylinder ---
    final_result = cyl.cut(cutter)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00036518/gpt_generated.stl")