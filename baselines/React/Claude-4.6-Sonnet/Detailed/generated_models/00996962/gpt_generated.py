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
        # Main plate dimensions
        plate_length = 1.5
        plate_width = 1.37143
        plate_height = 0.078171
    
        # Slot dimensions
        slot_length = 0.085714  # along X axis (length direction)
        slot_height = plate_height  # full height
    
        # Slot position: starts at 0.685714 from left edge
        # Plate is centered, so left edge is at x = -plate_length/2 = -0.75
        left_edge_x = -plate_length / 2
        slot_start_x = left_edge_x + 0.685714
        slot_center_x = slot_start_x + slot_length / 2
    
        # Create the main plate (centered at origin)
        plate = (
            cq.Workplane("XY")
            .box(plate_length, plate_width, plate_height)
        )
    
        # Cut the slot through the full width (Y direction) and full height (Z direction)
        # Working from the top face, cut down the full plate height
        result = (
            plate
            .faces(">Z")
            .workplane()
            .center(slot_center_x, 0)
            .rect(slot_length, plate_width)
            .cutBlind(plate_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00996962/gpt_generated.stl')
