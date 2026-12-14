
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Larger rectangle (door) in the X-Y plane
    door_length = 80   # along X
    door_width = 120   # along Y
    door_thickness = 5  # extruded along Z

    # Smaller rectangle (hinge) in the Y-Z plane
    # approximately half the length and width of the door
    hinge_width = 40   # along Y (half of door_width)
    hinge_height = 60  # along Z (half of door_length)
    hinge_thickness = 9  # extruded along X (almost twice door_thickness)

    # Create the larger rectangle (door) in the X-Y plane
    # Centered at origin, extruded in +Z
    door = (
        cq.Workplane("XY")
        .rect(door_length, door_width)
        .extrude(door_thickness)
    )

    # The door occupies X: [-40, 40], Y: [-60, 60], Z: [0, 5]
    # Connect the hinge at one edge of the door.
    # We'll connect at the left edge (X = -40) of the door.
    # The hinge is in the Y-Z plane, so it's extruded along X.
    # Hinge centered at Y=0, Z = hinge_height/2 (so it spans Z: [0, hinge_height])
    # Hinge extruded from X = -40 - hinge_thickness to X = -40 (touching the door edge)

    hinge_x_start = -door_length / 2 - hinge_thickness  # -40 - 9 = -49
    hinge_x_center = hinge_x_start + hinge_thickness / 2  # -49 + 4.5 = -44.5

    hinge = (
        cq.Workplane("YZ")
        .center(0, hinge_height / 2)  # center Y at 0, Z at hinge_height/2
        .rect(hinge_width, hinge_height)
        .extrude(hinge_thickness)  # extrudes in -X direction by default from YZ plane
    )

    # The default extrusion from YZ plane goes in -X direction.
    # We need to position it so it connects at X = -door_length/2
    # YZ plane extrudes in -X, so starting at X=0 going to X=-hinge_thickness
    # We need to translate it so the right face (X=0) aligns with X = -door_length/2
    hinge = hinge.translate((-door_length / 2, 0, 0))

    # Combine door and hinge
    result = door.union(hinge)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00524912/gpt_generated.stl")