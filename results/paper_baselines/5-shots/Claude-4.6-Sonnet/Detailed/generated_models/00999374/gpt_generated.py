
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the irregular rhombus points
    p1 = (-0.215997, -0.071707)
    p2 = (0.283196/2 - 0.086266, -0.571139/2 + 0.128415)
    p3 = (0.283196/2 + 0.154673, 0.571139/2 - 0.103869)
    p4 = (0.283196/3 - 0.094331, 0.571139 - 0.45031)

    # Create the main body by extruding the irregular rhombus
    main_body = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .close()
        .extrude(0.493701)
    )

    # Create the rectangular prism (arm/boom of the excavator)
    # Dimensions: 0.1323 x 0.78659 x 0.203642
    arm = (
        cq.Workplane("XY")
        .box(0.1323, 0.78659, 0.203642)
    )

    # Rotate by -41.7 degrees around Z-axis
    angle_rad = math.radians(-41.7)
    arm = arm.rotate((0, 0, 0), (0, 0, 1), -41.7)

    # Translate to position (0.223543, -0.361526, 0.301748)
    arm = arm.translate((0.223543, -0.361526, 0.301748))

    # Combine the main body and the arm
    result = main_body.union(arm)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00999374/gpt_generated.stl")