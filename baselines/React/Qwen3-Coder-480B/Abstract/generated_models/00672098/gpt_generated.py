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
        # Define U-shape parameters
        total_width = 20
        total_height = 30
        thickness = 5  # Thickness of the U walls
    
        # Create U-shape using 2D operations
        # Start with the left vertical bar
        result = cq.Workplane("XY").rect(thickness, total_height) \
                 .moveTo(total_width/2 - thickness/2, 0).rect(thickness, total_height) \
                 .moveTo(0, -total_height/2 + thickness/2).rect(total_width, thickness)
    
        # Extrude the U-shape by a small amount (5mm)
        result = result.extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672098/gpt_generated.stl')
