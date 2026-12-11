
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_radius = 50.0
    inner_radius = 46.0          # marginally smaller radius for the cut
    height = 20.0

    # Minor sector definition
    sector_angle_deg = 50.0      # minor sector angle
    start_angle_deg = -sector_angle_deg / 2.0
    end_angle_deg = sector_angle_deg / 2.0

    # --- Build outer solid: extruded circular sector ---
    outer_sector = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .radiusArc(
            (outer_radius * math.cos(math.radians(end_angle_deg)),
             outer_radius * math.sin(math.radians(end_angle_deg))),
            outer_radius
        )
        .lineTo(0, 0)
        .close()
        .extrude(height)
    )

    # --- Create inner sector sketch on top face and cut downward (negative extrude) ---
    # This removes the "inside" to leave a hollow-cylinder sector (a ring sector).
    result = (
        outer_sector
        .faces(">Z").workplane()
        .moveTo(0, 0)
        .radiusArc(
            (inner_radius * math.cos(math.radians(end_angle_deg)),
             inner_radius * math.sin(math.radians(end_angle_deg))),
            inner_radius
        )
        .lineTo(0, 0)
        .close()
        .cutBlind(-height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00684841/gpt_generated.stl")