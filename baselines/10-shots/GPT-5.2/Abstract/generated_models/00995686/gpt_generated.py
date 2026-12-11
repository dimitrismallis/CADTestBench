
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm / degrees) ---
    outer_d = 40.0
    inner_d = 28.0
    height = 60.0

    # Sector to remove (opening angle)
    cut_angle_deg = 90.0  # remove a 90° wedge from the ring
    cut_radius = outer_d / 2 + 2.0  # slightly larger than outer radius to guarantee full cut

    ro = outer_d / 2.0
    ri = inner_d / 2.0

    # --- Base hollow cylinder (tube) ---
    tube = (
        cq.Workplane("XY")
        .circle(ro)
        .circle(ri)
        .extrude(height)
    )

    # --- Create a wedge (sector) solid and subtract it ---
    # Build a sector profile on XY and extrude it through the full height.
    a0 = -cut_angle_deg / 2.0
    a1 =  cut_angle_deg / 2.0

    p0 = (0.0, 0.0)
    p1 = (cut_radius * math.cos(math.radians(a0)), cut_radius * math.sin(math.radians(a0)))
    p2 = (cut_radius * math.cos(math.radians(a1)), cut_radius * math.sin(math.radians(a1)))

    wedge = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .radiusArc(p2, cut_radius)  # arc centered at origin with given radius
        .close()
        .extrude(height)
    )

    final_result = tube.cut(wedge)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00995686/gpt_generated.stl")