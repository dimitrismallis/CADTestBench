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
        # Define parameters
        base_length = 100
        base_width = 50
        base_height = 5
    
        hole_length = base_length / 4  # 25
        hole_width = base_width / 4    # 12.5
        bottom_spacing = 5
    
        # Create the base plate
        base_plate = cq.Workplane("XY").box(base_length, base_width, base_height, centered=(True, True, False))
    
        # Create the hole sketch on the bottom face with spacing
        # Position the hole at the bottom with specified spacing
        hole_position_z = bottom_spacing
        hole_sketch = (
            cq.Workplane("XY", origin=(0, 0, hole_position_z))
            .rect(hole_length, hole_width)
        )
    
        # Cut the hole through the entire plate
        result = base_plate.faces("<Z").workplane().center(0, 0).rect(hole_length, hole_width).cutBlind(-base_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00684686/gpt_generated.stl')
