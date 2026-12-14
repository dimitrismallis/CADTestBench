
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_height = 0.381001
    cylinder_diameter = 1.5
    hole_diameter = 0.060198

    cylinder_radius = cylinder_diameter / 2
    hole_radius = hole_diameter / 2

    # Start on XY plane, draw outer circle and extrude to form cylinder
    result = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # Select the top face, set workplane, draw inner (hole) circle and cut through
    result = (
        result
        .faces(">Z")
        .workplane()
        .circle(hole_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520776/gpt_generated.stl")