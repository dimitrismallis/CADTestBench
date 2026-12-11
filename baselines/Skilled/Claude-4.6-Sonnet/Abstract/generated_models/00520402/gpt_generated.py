
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 20.0
    inner_radius = 14.0
    cylinder_height = 120.0
    notch_radius = 16.0   # radius of the semi-circular cut (fits between inner and outer)

    # Create the hollow cylinder (tube) by extruding an annular profile
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(cylinder_height)
    )

    # Create a semi-circular cutting tool positioned at the mid-height of the cylinder
    mid_z = cylinder_height / 2.0

    # The cutter is a half-cylinder (semi-circle extruded) oriented to cut through the wall
    # We build it on the XZ plane so it cuts across the cylinder horizontally
    cutter = (
        cq.Workplane("XY", origin=(0, 0, mid_z - notch_radius))
        .moveTo(0, 0)
        .lineTo(notch_radius, 0)
        .threePointArc((0, notch_radius), (-notch_radius, 0))
        .lineTo(0, 0)
        .close()
        .extrude(notch_radius * 2)   # extrude enough to cut through the wall thickness
    )

    # Rotate the cutter so it cuts into the side of the cylinder
    # We want the flat face of the semi-circle facing outward and the arc cutting inward
    cutter = cutter.rotate((0, 0, 0), (0, 0, 1), 90)

    # Also extrude the cutter outward so it fully intersects the cylinder wall
    # Re-build cutter aligned to cut through the cylinder from the +Y side
    cutter = (
        cq.Workplane("XZ", origin=(0, 0, mid_z))
        .moveTo(0, 0)
        .lineTo(notch_radius, 0)
        .threePointArc((0, notch_radius), (-notch_radius, 0))
        .lineTo(0, 0)
        .close()
        .extrude(outer_radius + 5)   # extrude in Y direction through the wall
    )

    # Perform the boolean cut
    result = hollow_cylinder.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520402/gpt_generated.stl")