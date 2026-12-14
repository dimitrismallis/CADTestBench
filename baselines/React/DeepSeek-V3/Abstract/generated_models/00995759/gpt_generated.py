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
        # Create a rectangular box (100mm long, 60mm wide, 20mm tall)
        box = cq.Workplane("XY").box(100, 60, 20)
    
        # Calculate semi-circle parameters
        face_width = 100  # Same as box length
        radius = face_width * 0.35  # 35% of face width
        margin = face_width * 0.1  # 10% margin
    
        # Select the front face and create centered semi-circle cutout
        result = (
            box.faces(">Y")  # Select front face (positive Y direction)
            .workplane()
            .moveTo(-(face_width/2 - margin), 0)  # Start at left with margin
            .hLine(face_width - 2*margin)  # Draw the flat base
            .radiusArc((0, radius), radius)  # Draw centered semi-circle
            .close()         # Close the wire
            .cutThruAll()    # Cut through the entire box
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00995759/gpt_generated.stl')
