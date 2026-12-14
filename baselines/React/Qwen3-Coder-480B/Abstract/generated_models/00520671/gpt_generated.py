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
        # Step 1: Create base cylinder and slightly extrude it
        base_cylinder = cq.Workplane("XY").circle(20).extrude(10)
    
        # Step 2: Create second cylinder in the middle of the first one and extrude it
        # The second cylinder will be taller than the first one
        second_cylinder = base_cylinder.faces(">Z").workplane().circle(8).extrude(15)
    
        # Step 3: Cut off a small rectangle in the first cylinder, positioning it on the right side of the second cylinder
        # We need to create a side cut, so we'll work on the YZ plane at the X position of the second cylinder's right side
        result = (
            second_cylinder
            .workplane(offset=-5, centerOption="ProjectedOrigin")  # Workplane at mid-height of the first cylinder
            .center(8, 0)  # Move to the right side of the inner cylinder (radius 8)
            .rect(5, 8)    # Create a small rectangle
            .cutBlind(-20) # Cut through the entire cylinder (negative because we're cutting in -X direction)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520671/gpt_generated.stl')
