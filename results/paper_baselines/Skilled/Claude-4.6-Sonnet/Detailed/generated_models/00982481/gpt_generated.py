
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_height = 0.681818
    cylinder_diameter = 0.681818
    cylinder_radius = cylinder_diameter / 2

    cap_diameter = 1.5
    cap_height = 0.252273

    # Create the main cylinder
    main_cylinder = (
        cq.Workplane("XY")
        .circle(cylinder_radius)
        .extrude(cylinder_height)
    )

    # Create the larger cap cylinder near the top of the main cylinder
    # Place it so it sits on top of the main cylinder
    cap_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=cylinder_height)
        .circle(cap_diameter / 2)
        .extrude(cap_height)
    )

    # Combine both parts
    final_result = main_cylinder.union(cap_cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00982481/gpt_generated.stl")