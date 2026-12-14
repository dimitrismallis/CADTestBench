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
        # Define the triangle vertices
        base_length = 0.150756
        height = 1.5
        extrude_height = 0.188445
    
        # Create the triangle points
        # Base points
        x1 = -base_length / 2
        x2 = base_length / 2
        y = 0
        # Apex point
        x3 = 0
        y3 = height
    
        # Create the triangle sketch and extrude
        result = (
            cq.Workplane("XY")
            .moveTo(x1, y)
            .lineTo(x2, y)
            .lineTo(x3, y3)
            .close()
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670466/gpt_generated.stl')
