import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Plate dimensions
        plate_length = 1.5
        plate_width = 1.0 * 2 / 3 * plate_length  # ≈ 1.37143
        plate_height = 0.078171
    
        # Slot (groove) dimensions
        slot_width = 0.085714
        slot_height = plate_height  # spans the full height of the plate
    
        # Slot position: left edge of slot is 0.685714 from left edge of plate
        slot_left_from_left = 0.685714
        slot_center_x = slot_left_from_left + slot_width / 2 - plate_length / 2  # relative to plate center
    
        # Plate base
        plate = (
            cq.Workplane("XY")
            .box(plate_length, plate_width, plate_height, centered=True)
        )
    
        # Cut the slot through the plate (centered in Y, full height in Z)
        result = (
            plate
            .faces(">X")  # front profile (max X face)
            .workplane(centerOption="CenterOfMass")
            .center(slot_center_x, 0)
            .rect(slot_width, slot_height)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996962/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996962/gpt_generated.step')
