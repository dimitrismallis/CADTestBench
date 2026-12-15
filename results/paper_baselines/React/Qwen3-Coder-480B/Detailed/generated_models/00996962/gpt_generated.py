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
        # Define parameters
        plate_length = 1.5
        plate_width = 1.37143
        plate_height = 0.078171
    
        slot_length = 0.085714
        slot_height = plate_height
        slot_start_from_left = 0.685714
    
        # Create the base plate
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_height)
    
        # Select the front face (+Y face) and create a workplane
        # The front face is centered at (0, plate_width/2, 0)
        # We need to position the slot 0.685714 units from the left edge
        # The left edge is at -plate_length/2, so the slot center is at:
        # (-plate_length/2) + slot_start_from_left + slot_length/2
    
        slot_center_x = -plate_length/2 + slot_start_from_left + slot_length/2
    
        # Work on the front face
        result = (plate
                  .faces(">Y")  # Select front face
                  .workplane()  # Create workplane on front face
                  .center(slot_center_x, 0)  # Move to slot center
                  .rect(slot_length, slot_height)  # Draw slot rectangle
                  .cutBlind(-0.1))  # Cut into the plate (negative because we're cutting inward)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00996962/gpt_generated.stl')
