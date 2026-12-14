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
        # Dimensions
        length = 1.5
        width = 0.40625
        height = 0.023438
    
        hole_d = 0.046875
    
        # Padding values
        side_padding = 0.048699
        width_padding = 0.039062
        left_padding = 0.242188
        right_padding = 0.242228
    
        # Create base box, centered at (0,0,0)
        base = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Calculate hole positions
        # 1. First hole: centered along width, near one end (side_padding from end)
        hole1_x = -length/2 + side_padding
        hole1_y = 0  # centered along width
    
        # 2. Second hole: near opposite end, left side (left_padding from end, width_padding from edge)
        hole2_x = length/2 - left_padding
        hole2_y = width/2 - width_padding
    
        # 3. Third hole: near opposite end, right side (right_padding from end, width_padding from edge)
        hole3_x = length/2 - right_padding
        hole3_y = -width/2 + width_padding
    
        # Drill holes
        holes = [
            (hole1_x, hole1_y),
            (hole2_x, hole2_y),
            (hole3_x, hole3_y)
        ]
    
        part = (
            base
            .faces(">Z").workplane()
            .pushPoints(holes)
            .hole(hole_d)
        )
    
        # Move the part up so the base is at Z=0
        part = part.translate((0, 0, height/2))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996473/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996473/gpt_generated.step')
