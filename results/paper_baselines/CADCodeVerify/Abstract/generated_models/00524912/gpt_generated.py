import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    door_length = 40
    door_width = 20
    door_thickness = 4

    hinge_length = door_length / 2
    hinge_width = door_width / 2
    hinge_thickness = door_thickness * 1.8  # almost twice as thick

    # Create the door (XY plane, centered at origin)
    door = cq.Workplane("XY").box(door_length, door_width, door_thickness, centered=True)

    # The hinge (YZ plane), centered at the same point as the door
    # Place the hinge so its center coincides with the center of the door
    hinge = (
        cq.Workplane("YZ")
        .box(hinge_thickness, hinge_width, hinge_length, centered=True)
        .translate((0, 0, 0.0))  # No translation needed, already centered
    )

    # Combine both parts
    result = door.union(hinge)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00524912/gpt_generated.stl')