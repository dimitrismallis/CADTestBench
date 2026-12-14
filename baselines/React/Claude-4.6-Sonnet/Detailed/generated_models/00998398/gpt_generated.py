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
        mid_height = 0.280088  # not directly used in vertex coords but defined
        top_height = 0.204477
        bottom_height = 0.279461
        mid_shift = 0.004644
        bottom_shift = 0.002349
    
        # Define the 5 vertices of the irregular pentagon
        top = (0, top_height)
        mid_left = (-mid_length / 2 + mid_shift, 0)
        bot_left = (-bottom_length / 2 + bottom_shift, -bottom_height)
        bot_right = (bottom_length / 2 + bottom_shift, -bottom_height)
        mid_right = (mid_length / 2 + mid_shift, 0)
    
        # Create the pentagonal prism using CadQuery
        result = (
            cq.Workplane("XY")
            .moveTo(top[0], top[1])
            .lineTo(mid_left[0], mid_left[1])
            .lineTo(bot_left[0], bot_left[1])
            .lineTo(bot_right[0], bot_right[1])
            .lineTo(mid_right[0], mid_right[1])
            .close()
            .extrude(extrude_length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998398/gpt_generated.stl')
