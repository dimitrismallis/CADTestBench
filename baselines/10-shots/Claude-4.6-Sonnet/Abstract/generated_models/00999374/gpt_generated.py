
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Shovel Excavator Bucket ---

    # Define an irregular rhombus (quadrilateral) for the bucket body
    # Points forming an irregular rhombus shape
    p1 = (0, 0)
    p2 = (80, 10)
    p3 = (70, 50)
    p4 = (-10, 40)

    bucket = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .close()
        .extrude(30)
    )

    # --- Arm / Handle ---
    # Attach a rectangular prism to the center of one of the extruded edges.
    # We'll use the edge between p1 and p2 (the bottom edge of the rhombus).
    # The center of that edge in XY is the midpoint of p1 and p2.
    edge_mid_x = (p1[0] + p2[0]) / 2.0  # = 40
    edge_mid_y = (p1[1] + p2[1]) / 2.0  # = 5

    # Compute the direction along the edge p1->p2 to orient the arm perpendicular to it
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    length = math.sqrt(dx**2 + dy**2)
    # Perpendicular direction (pointing outward / downward from the bucket)
    perp_x = dy / length   #  outward normal
    perp_y = -dx / length

    # Arm dimensions
    arm_length = 100  # how far the arm extends
    arm_width = 12    # width of the arm cross-section
    arm_height = 30   # same as bucket extrusion depth (Z)

    # The arm extends from the edge midpoint outward along the perpendicular direction.
    # We'll build the arm as a box and position it correctly.
    # The arm center in XY:
    arm_center_x = edge_mid_x + perp_x * (arm_length / 2.0)
    arm_center_y = edge_mid_y + perp_y * (arm_length / 2.0)
    arm_center_z = 15  # half of arm_height (centered in Z)

    # Angle of the arm relative to X axis
    angle_deg = math.degrees(math.atan2(perp_y, perp_x))

    # Create the arm as a box, then rotate and translate into position
    arm = (
        cq.Workplane("XY")
        .box(arm_length, arm_width, arm_height)
        # Rotate in XY plane to align with perpendicular direction
        .rotate((0, 0, 0), (0, 0, 1), angle_deg)
        # Translate to correct position
        .translate((arm_center_x, arm_center_y, arm_center_z))
    )

    # --- Combine bucket and arm ---
    result = bucket.union(arm)

    # --- Add a small cylindrical pin/joint where arm meets bucket ---
    pin = (
        cq.Workplane("XY")
        .circle(6)
        .extrude(30)
        .translate((edge_mid_x, edge_mid_y, 0))
    )

    result = result.union(pin)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00999374/gpt_generated.stl")