
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units: inches
    plate_side = 1.3125
    plate_thk = 0.0625

    hole_d = 0.05
    corner_offset = 0.10  # "near a corner" (distance from each edge)

    cyl_od = 1.0
    cyl_id = 0.9375
    cyl_h = 0.6875

    z_shift = 0.03125

    # Base plate
    plate = (
        cq.Workplane("XY")
        .box(plate_side, plate_side, plate_thk, centered=True)
        .faces(">Z").workplane()
        .pushPoints([
            ( plate_side/2 - corner_offset,  plate_side/2 - corner_offset),
            (-plate_side/2 + corner_offset,  plate_side/2 - corner_offset),
            (-plate_side/2 + corner_offset, -plate_side/2 + corner_offset),
            ( plate_side/2 - corner_offset, -plate_side/2 + corner_offset),
        ])
        .hole(hole_d)
    )

    # Hollow cylinder (tube), centered at origin; tall enough to pass through plate
    tube = (
        cq.Workplane("XY")
        .circle(cyl_od / 2)
        .circle(cyl_id / 2)
        .extrude(cyl_h, both=True)  # centered about XY plane so it intersects the plate
    )

    # Union and translate entire assembly in +Z
    final_result = plate.union(tube).translate((0, 0, z_shift))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00983173/gpt_generated.stl")