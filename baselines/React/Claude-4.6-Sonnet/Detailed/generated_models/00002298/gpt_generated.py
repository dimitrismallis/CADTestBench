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
        # Main rectangular prism dimensions
        length = 0.75
        width = 0.28043
        height = 0.02045
    
        # Cut-out dimensions
        cut_length = 0.318403
        cut_width = 0.157741
    
        # Cut-out offset above midpoint of width
        cut_offset_y = 0.021963
    
        # Create the main rectangular prism (centered at origin)
        result = cq.Workplane("XY").box(length, width, height)
    
        # Create the cut-out on the top face
        # Centered along length (x=0), offset above midpoint of width (y=cut_offset_y)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(0, cut_offset_y)
            .rect(cut_length, cut_width)
            .cutThruAll()
        )
    
        # Rotate -90 degrees around X-axis
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # After rotation, the part should be centered
        # The rotation transforms Y -> Z and Z -> -Y
        # Original center was at (0, 0, 0), so it remains centered
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00002298/gpt_generated.stl')
