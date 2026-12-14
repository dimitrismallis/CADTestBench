
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Shovel "bucket" (irregular rhombus) profile points (in XY), extruded in +Z
    p0 = (-45, -10)
    p1 = (35, -25)
    p2 = (55,  15)
    p3 = (-25, 30)
    bucket_thk = 18.0

    # Handle/arm (rectangular prism) dimensions
    arm_len = 90.0   # along X
    arm_w   = 22.0   # along Y
    arm_h   = 26.0   # along Z

    # --- Build bucket from irregular rhombus sketch ---
    bucket = (
        cq.Workplane("XY")
        .polyline([p0, p1, p2, p3])
        .close()
        .extrude(bucket_thk)
        # soften a bit to look more "tool-like"
        .edges("|Z").fillet(2.0)
        .faces(">Z").edges().fillet(1.0)
    )

    # --- Attach rectangular prism to the center of one extruded edge ---
    # Choose the "rightmost" vertical edge (max X) and build a workplane at its center.
    # Then create a rectangular prism centered on that workplane and extrude along +X.
    arm = (
        bucket
        .edges("|Z").sortBy(lambda e: e.Center().x).last()
        .workplane(centerOption="CenterOfMass")
        .transformed(rotate=cq.Vector(0, 90, 0))  # make workplane normal point along +X
        .rect(arm_w, arm_h)
        .extrude(arm_len, combine=True)
        .edges("|X").fillet(1.5)
    )

    final_result = arm
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00999374/gpt_generated.stl")