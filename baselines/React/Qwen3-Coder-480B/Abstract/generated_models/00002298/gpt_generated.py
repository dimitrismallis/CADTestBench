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
        base_length = 100.0
        base_width = 50.0
        base_height = 10.0
    
        cutout_length = 30.0
        cutout_width = 20.0
        cutout_depth = 6.0  # Depth of the cut
    
        # Create the base rectangle and extrude it
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Calculate position for the cut-out (midpoint of length, slightly above midpoint of height)
        # Since the box is centered, midpoint of length is at X=0
        # Slightly above midpoint of height - let's place it at 1/4 of height above center
        cutout_z_position = base_height / 4  # This is how much above midpoint we want to place it
    
        # Create the cut-out by selecting the front face, creating a workplane, 
        # moving to the desired position, and making a blind cut
        result = (base
                  .faces(">Y")  # Select front face
                  .workplane()  # Create workplane on front face
                  .center(0, cutout_z_position)  # Move to desired position (X=0, Z=slightly above midpoint)
                  .rect(cutout_length, cutout_width)  # Create cut-out rectangle
                  .cutBlind(-cutout_depth))  # Cut into the solid
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00002298/gpt_generated.stl')
