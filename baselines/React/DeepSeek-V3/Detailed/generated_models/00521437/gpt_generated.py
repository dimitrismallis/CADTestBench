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
        plate_length = 0.03547
        plate_width = 1.27689
        plate_height = 0.14188
    
        # Hole dimensions
        hole_length = 0.03547
        hole_width = 0.5677508
        hole_height = 0.094585
    
        # Padding between holes
        hole_padding = 0.047292
    
        # Calculate hole positions (centered with padding)
        total_hole_space = hole_width * 2 + hole_padding
        hole_y_offset = total_hole_space / 2 - hole_width/2
    
        # Create main plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_height)
        )
    
        # Create holes (centered on plate)
        plate_with_holes = (
            plate.faces(">Z").workplane()
            .rect(hole_length, hole_width, forConstruction=True)
            .center(0, -hole_y_offset)
            .rect(hole_length, hole_width)
            .cutBlind(-hole_height)
            .rect(hole_length, hole_width, forConstruction=True)
            .center(0, 2*hole_y_offset)
            .rect(hole_length, hole_width)
            .cutBlind(-hole_height)
        )
    
        # Translate the final part (centered in z with y offset)
        final_part = plate_with_holes.translate((0, 0.111555, 0))
    
        return final_part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521437/gpt_generated.stl')
