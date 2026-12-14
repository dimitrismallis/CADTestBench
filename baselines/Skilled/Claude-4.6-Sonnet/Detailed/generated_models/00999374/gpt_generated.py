
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Rhombus points
    pts = [
        (-0.215997, -0.071707),
        (0.283196/2 - 0.086266, -0.571139/2 + 0.128415),
        (0.283196/2 + 0.154673, 0.571139/2 - 0.103869),
        (0.283196/3 - 0.094331, 0.571139 - 0.45031),
    ]
    extrude_height = 0.493701

    # Rectangular prism dimensions
    rect_l = 0.1323
    rect_w = 0.78659
    rect_h = 0.203642

    # Transform parameters
    rot_z = -41.7  # degrees
    translate = (0.223543, -0.361526, 0.301748)

    # --- Main Body: Irregular Rhombus Extruded ---
    # Build the rhombus profile as a closed wire using lineTo
    body = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
        .extrude(extrude_height)
    )

    # --- Rectangular Prism (arm/bucket connector) ---
    # Create centered box, then rotate and translate
    arm = (
        cq.Workplane("XY")
        .box(rect_l, rect_w, rect_h, centered=(True, True, True))
    )

    # Get the solid shape, apply rotation and translation
    arm_solid = arm.val()

    # Rotate around Z axis by rot_z degrees
    arm_rotated = arm_solid.rotate(
        cq.Vector(0, 0, 0),
        cq.Vector(0, 0, 1),
        rot_z
    )

    # Translate to target position
    arm_translated = arm_rotated.translate(
        cq.Vector(translate[0], translate[1], translate[2])
    )

    # Wrap back into a Workplane
    arm_wp = cq.Workplane("XY").add(arm_translated)

    # --- Combine body and arm ---
    # Union the two parts together
    body_solid = body.findSolid()
    arm_solid_final = arm_wp.findSolid()

    combined = body_solid.fuse(arm_solid_final)

    final_result = cq.Workplane("XY").add(combined)

    return final_result


final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00999374/gpt_generated.stl")