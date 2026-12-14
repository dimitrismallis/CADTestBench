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
        # Main dimensions
        length = 0.00875
        width = 0.74801
        height = 0.03125
    
        # Create base rectangle
        base = cq.Workplane("XY").box(length, width, height)
    
        # Cutout dimensions and position
        cutout_length = length/4  # Approximately 1/4th of main length
        cutout_width = 0.1625
        cutout_height = 0.0125
        cutout_x_offset = 0.01875 - length/2  # Position from left edge
        cutout_y_offset = width/2 - cutout_width/2  # Center vertically
    
        # Create and position cutout
        result = (
            base
            .faces(">Z")  # Select top face
            .workplane()
            .transformed(offset=(cutout_x_offset, cutout_y_offset, -height/2))
            .rect(cutout_length, cutout_width)
            .cutBlind(cutout_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997068/gpt_generated.stl')
