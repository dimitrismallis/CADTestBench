
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base plate dimensions (units as given)
    L = 1.5
    W = 1.37143
    H = 0.078171

    # Slot dimensions
    slot_len = 0.085714   # along X (length direction)
    slot_height = H       # spans entire plate height
    # Slot placement: left edge of slot is 0.685714 from left edge of plate
    slot_left_from_left_edge = 0.685714

    # Derived slot center X position relative to plate center (origin)
    # Plate spans X from -L/2 to +L/2. Left edge is at -L/2.
    # Slot center = left_edge + offset_to_slot_left + slot_len/2
    slot_center_x = (-L / 2.0) + slot_left_from_left_edge + (slot_len / 2.0)

    # Build plate (centered on origin)
    plate = cq.Workplane("XY").box(L, W, H, centered=True)

    # Cut the slotted groove from the front face (Y- face), through the entire width
    # Sketch on the front profile (Y- face): rectangle in X-Z plane with height = plate height.
    result = (
        plate
        .faces("<Y").workplane(centerOption="CenterOfMass")
        .center(slot_center_x, 0.0)          # X shift; Z stays centered
        .rect(slot_len, slot_height)         # width along X, height along Z
        .cutThruAll()                        # cut through Y (plate width)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00996962/gpt_generated.stl")