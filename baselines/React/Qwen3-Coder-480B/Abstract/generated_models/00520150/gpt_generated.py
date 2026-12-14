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
        # Create an L shape using lines to define the profile
        l_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(0, 30)      # Up
            .lineTo(10, 30)     # Right
            .lineTo(10, 10)     # Down
            .lineTo(30, 10)     # Right
            .lineTo(30, 0)      # Down
            .close()            # Back to start
        )
    
        # Extrude the 2D L shape to create a 3D solid
        result = l_shape.extrude(5)  # Extrude 5mm thick
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520150/gpt_generated.stl')
