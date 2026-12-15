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
        # Define the dimensions of the L-bracket
        horizontal_length = 50  # Length of horizontal part
        vertical_length = 80    # Length of vertical part
        thickness = 10          # Thickness of the bracket
    
        # Create the L bracket using a 2D sketch and extrusion
        # Draw the L shape in 2D
        l_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(horizontal_length, 0)
            .lineTo(horizontal_length, thickness)
            .lineTo(thickness, thickness)
            .lineTo(thickness, vertical_length)
            .lineTo(0, vertical_length)
            .close()
        )
    
        # Extrude the 2D shape to create the 3D bracket
        l_bracket = l_shape.extrude(thickness)
    
        return l_bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672291/gpt_generated.stl')
