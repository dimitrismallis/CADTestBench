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
        # Define trapezium dimensions
        base_length = 0.3
        top_length = 0.225
        height = 0.1875
        extrude_length = 0.75
    
        # Calculate coordinates for the trapezium vertices (centered at origin)
        # Bottom base: from (-base_length/2, 0) to (base_length/2, 0)
        # Top base: from (-top_length/2, height) to (top_length/2, height)
    
        x_bottom_left = -base_length / 2
        x_bottom_right = base_length / 2
        y_bottom = 0
    
        x_top_left = -top_length / 2
        x_top_right = top_length / 2
        y_top = height
    
        # Create the trapezium sketch
        trapezium_sketch = (
            cq.Sketch()
            .segment((x_bottom_left, y_bottom), (x_bottom_right, y_bottom))  # Bottom base
            .segment((x_bottom_right, y_bottom), (x_top_right, y_top))       # Right side
            .segment((x_top_right, y_top), (x_top_left, y_top))              # Top base
            .segment((x_top_left, y_top), (x_bottom_left, y_bottom))         # Left side
            .assemble()
        )
    
        # Extrude the trapezium to create the prism
        result = cq.Workplane("XY").placeSketch(trapezium_sketch).extrude(extrude_length)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998283/gpt_generated.stl')
