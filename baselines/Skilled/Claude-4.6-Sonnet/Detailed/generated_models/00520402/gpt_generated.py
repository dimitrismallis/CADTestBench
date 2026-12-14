
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.75
    outer_radius = 0.078575 / 2
    inner_radius = 0.058318 / 2
    cut_diameter = 0.078654
    cut_radius = cut_diameter / 2

    # Create the hollow cylinder (tube)
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Create a semi-circular cutting tool
    # The semi-circle will be used to cut from the middle of the cylinder
    # We build the semi-circle profile on the XZ plane, centered at mid-height
    mid_height = height / 2

    # Build the semi-circular cut profile on the YZ plane
    # The cut goes through the cylinder radially at mid-height
    cut_profile = (
        cq.Workplane("XZ")
        .workplane(offset=0)
        .transformed(offset=cq.Vector(0, 0, mid_height))
        .moveTo(0, 0)
        .lineTo(cut_radius, 0)
        .threePointArc((0, cut_radius), (-cut_radius, 0))
        .lineTo(0, 0)
        .close()
        .extrude(outer_radius * 3, both=True)
    )

    # Cut the semi-circular shape from the middle of the hollow cylinder
    result = hollow_cylinder.cut(cut_profile)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520402/gpt_generated.stl")