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
        # Main block dimensions
        length = 0.448905
        width = 0.75
        height = 0.136861
    
        # Hole dimensions
        hole_length = 0.328467
        hole_width = 0.229927
        hole_spacing = 0.104015
    
        # Calculate hole positions
        hole_x_offset = (hole_spacing + hole_length) / 2
    
        # Create the base block
        block = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Create holes with rounded corners
        hole = (
            cq.Workplane("XY")
            .rect(hole_length, hole_width)
            .extrude(height)
            .edges("|Z")
            .fillet(0.02)  # Fillet the vertical edges for rounded corners
        )
    
        # Position and subtract holes from main block
        result = (
            block
            .cut(hole.translate((-hole_x_offset, 0, 0)))
            .cut(hole.translate((hole_x_offset, 0, 0)))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997878/gpt_generated.stl')
