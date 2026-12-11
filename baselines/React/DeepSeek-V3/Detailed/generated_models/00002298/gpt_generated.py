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
        # Main prism dimensions
        length = 0.75
        width = 0.28043
        height = 0.02045
    
        # Cut-out dimensions and offset
        cut_length = 0.318403
        cut_width = 0.157741
        y_offset = 0.021963
    
        # Create main prism
        part = cq.Workplane("XY").box(length, width, height)
    
        # Create cut-out (centered in X, offset in Y)
        # Make cut-out taller than main prism to ensure clean cut
        cutout = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, height * 2)
            .translate((0, y_offset, 0))
        )
    
        # Subtract cut-out from main prism
        part = part.cut(cutout)
    
        # Rotate -90° around X-axis and center
        part = part.rotate((0,0,0), (1,0,0), -90)
    
        # Center the part in 3D space
        part = part.translate((0, height/2, width/2))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00002298/gpt_generated.stl')
