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
        base_length = 20
        base_width = 10
        base_height = 2
    
        hollow_length = base_length / 2
        hollow_width = base_width / 2
    
        second_length = base_length * 3/4
        second_width = base_width * 3/4
        second_height = base_height / 4
    
        tiny_length = 1
        tiny_width = 0.5
        tiny_height = 0.2
    
        # Step 1: Create base rectangle and extrude it
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Step 2: Create hollow in center (half size)
        hollow = cq.Workplane("XY").rect(hollow_length, hollow_width).extrude(base_height)
        base_with_hollow = base.cut(hollow)
    
        # Step 3: Create second shape on top of first (3/4 size, 1/4 extrusion)
        second_shape = cq.Workplane("XY").workplane(offset=base_height).rect(second_length, second_width).extrude(second_height)
        combined = base_with_hollow.add(second_shape)
    
        # Step 4: Create two tiny rectangles and position them
        # Position them on either side of the second shape's centerline (X-axis)
        # and slightly below its centerline (Y-axis)
    
        # Calculate positions
        tiny_x_offset = second_length / 2 + tiny_length / 2 + 0.5  # Slightly away from second shape center
        tiny_y_offset = 0.5 + tiny_width / 2  # Slightly below the centerline
    
        # Create first tiny rectangle (left side)
        tiny1 = cq.Workplane("XY").workplane(offset=base_height).center(-tiny_x_offset, -tiny_y_offset).rect(tiny_length, tiny_width).extrude(tiny_height)
    
        # Create second tiny rectangle (right side)
        tiny2 = cq.Workplane("XY").workplane(offset=base_height).center(tiny_x_offset, -tiny_y_offset).rect(tiny_length, tiny_width).extrude(tiny_height)
    
        # Combine everything
        final_result = combined.add(tiny1).add(tiny2)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00522865/gpt_generated.stl')
