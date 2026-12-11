
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    plate_len = 1.5
    plate_wid = 1.37143
    plate_h   = 0.078171

    slot_len_x = 0.085714          # slot length along X on the front face
    slot_h_z   = plate_h           # spans full plate height
    slot_depth_y = plate_wid        # cut through the plate thickness (Y direction)

    # Slot placement: its LEFT edge is 0.685714 from the left edge of the plate
    slot_left_from_left_edge = 0.685714
    x_left_edge = -plate_len / 2.0
    slot_center_x = x_left_edge + slot_left_from_left_edge + slot_len_x / 2.0

    # --- Base plate ---
    plate = cq.Workplane("XY").box(plate_len, plate_wid, plate_h, centered=True)

    # --- Slotted groove cut from the front profile (front = -Y face) ---
    # On the -Y face, the sketch plane is XZ. We cut in +Y through the whole width.
    result = (
        plate
        .faces("<Y").workplane(centerOption="CenterOfMass")
        .center(slot_center_x, 0.0)                 # (X, Z) on the XZ workplane
        .rect(slot_len_x, slot_h_z)
        .cutBlind(-slot_depth_y)                    # negative to cut into the solid (+Y direction)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00996962/gpt_generated.stl")