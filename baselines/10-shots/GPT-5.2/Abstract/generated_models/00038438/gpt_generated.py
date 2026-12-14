
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Rhombus parameters (mm)
    side = 40.0                 # side length
    acute_angle_deg = 60.0      # interior acute angle
    height = 15.0               # extrusion height

    a = math.radians(acute_angle_deg)

    # Construct rhombus vertices in XY:
    # v0=(0,0), v1=(side,0), v2=v1 + side*(cos(a), sin(a)), v3=v0 + side*(cos(a), sin(a))
    v0 = (0.0, 0.0)
    v1 = (side, 0.0)
    v2 = (side + side * math.cos(a), side * math.sin(a))
    v3 = (side * math.cos(a), side * math.sin(a))

    rhombus = (
        cq.Workplane("XY")
        .polyline([v0, v1, v2, v3, v0])
        .close()
        .extrude(height)
    )

    # Optional: center the solid about the origin in XY for convenience
    final_result = rhombus.translate((-side / 2.0, -(side * math.sin(a)) / 2.0, 0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00038438/gpt_generated.stl")