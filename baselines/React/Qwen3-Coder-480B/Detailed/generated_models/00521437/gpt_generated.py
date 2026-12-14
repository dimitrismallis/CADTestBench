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
        # Define dimensions
        plate_length = 0.03547
        plate_width = 1.27689
        plate_height = 0.14188
    
        hole_length = 0.03547
        hole_width = 0.5677508
        hole_height = 0.094585
    
        spacing = 0.047292
        y_offset = 0.111555
    
        # Create the base plate
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_height)
    
        # Calculate positions for the holes
        # Total space needed for holes plus spacing
        total_hole_space = 2 * hole_width + spacing
        margin = (plate_width - total_hole_space) / 2
    
        # Positions for the centers of the holes (relative to plate center)
        # First hole center Y position
        hole1_y = -plate_width/2 + margin + hole_width/2
        # Second hole center Y position
        hole2_y = plate_width/2 - margin - hole_width/2
    
        # Create both holes using pushPoints for cleaner code
        final_part = (
            plate
            .faces(">Z")
            .workplane()
            .pushPoints([(0, hole1_y), (0, hole2_y)])
            .rect(hole_length, hole_width)
            .cutBlind(-hole_height)
        )
    
        # Translate the part to achieve the required offset
        # Center in X (no offset needed)
        # Offset in Y by 0.111555
        # Center in Z direction (since box is created centered, no Z translation needed)
        final_part = final_part.translate((0, y_offset, 0))
    
        return final_part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521437/gpt_generated.stl')
