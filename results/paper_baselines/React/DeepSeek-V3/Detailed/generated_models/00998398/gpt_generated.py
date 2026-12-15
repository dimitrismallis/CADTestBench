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
        # Parameters
        extrude_length = 0.75
        mid_length = 0.234841
        bottom_length = 0.11742
        mid_height = 0.280088
        top_height = 0.204477
        bottom_height = 0.279461
        mid_shift = 0.004644
        bottom_shift = 0.002349
    
        # Calculate vertex positions
        top_vertex = (0, top_height)
        middle_left = (-mid_length/2 + mid_shift, 0)
        bottom_left = (-bottom_length/2 + bottom_shift, -bottom_height)
        bottom_right = (bottom_length/2 + bottom_shift, -bottom_height)
        middle_right = (mid_length/2 + mid_shift, 0)
    
        # Create the pentagon and extrude
        prism = (
            cq.Workplane("XY")
            .moveTo(*top_vertex)
            .lineTo(*middle_left)
            .lineTo(*bottom_left)
            .lineTo(*bottom_right)
            .lineTo(*middle_right)
            .close()
            .extrude(extrude_length)
        )
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998398/gpt_generated.stl')
