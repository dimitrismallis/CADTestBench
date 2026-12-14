
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Larger rectangle (door panel) in X-Y plane
    door_length = 80.0   # along X
    door_width  = 120.0  # along Y
    door_extrude = 5.0   # thickness along Z

    # Smaller rectangle (hinge plate) in Y-Z plane
    # approximately half the length and width of the door
    hinge_length = 40.0  # along Y (half of door_width ≈ 60, using 40 for visual clarity)
    hinge_width  = 40.0  # along Z (half of door_length)
    hinge_extrude = 9.0  # extruded almost twice as much as door (5 * ~1.8 = 9)

    # --- Larger rectangle: door panel in X-Y plane ---
    # Centered at origin, extends in Z
    door = (
        cq.Workplane("XY")
        .rect(door_length, door_width)
        .extrude(door_extrude)
    )

    # --- Smaller rectangle: hinge plate in Y-Z plane ---
    # The hinge should share one edge with the door.
    # The door occupies X from -door_length/2 to +door_length/2,
    # Y from -door_width/2 to +door_width/2,
    # Z from 0 to door_extrude.
    #
    # We place the hinge in the Y-Z plane at X = door_length/2 (right edge of door).
    # The hinge is centered at the same Y center (0) and same Z center (door_extrude/2)
    # as the door, but lives in the Y-Z plane.
    #
    # Hinge center in world coords:
    #   X = door_length/2  (shared edge)
    #   Y = 0              (same Y center as door)
    #   Z = door_extrude/2 (same Z center as door)

    hinge_center_x = door_length / 2.0
    hinge_center_y = 0.0
    hinge_center_z = door_extrude / 2.0

    # Build hinge on the YZ plane, then translate to the shared edge
    # YZ plane has normal along X; extrude goes in +X direction
    hinge = (
        cq.Workplane(
            cq.Plane(
                origin=(hinge_center_x, hinge_center_y, hinge_center_z),
                xDir=(0, 1, 0),
                normal=(1, 0, 0)   # normal points in +X, so extrude goes in +X
            )
        )
        .rect(hinge_length, hinge_width)   # hinge_length along Y, hinge_width along Z
        .extrude(hinge_extrude)
    )

    # --- Combine both parts ---
    final_result = door.union(hinge)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00524912/gpt_generated.stl")