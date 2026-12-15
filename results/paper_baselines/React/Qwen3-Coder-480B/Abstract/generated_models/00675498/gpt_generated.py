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
        rect_length = 10.0
        rect_width = 5.0
        trap_base2 = 6.0
        trap_height = 5.0
        extrude_depth = 3.0
    
        # Create a single continuous sketch by drawing the outline
        sketch = (
            cq.Sketch()
            # Start at bottom left corner and draw counter-clockwise
            .segment((-rect_length/2, -rect_width/2), (rect_length/2, -rect_width/2))  # Bottom side
            .segment((rect_length/2, -rect_width/2), (rect_length/2, rect_width/2))    # Right side
            .segment((rect_length/2, rect_width/2), (trap_base2/2, rect_width/2 + trap_height))  # To trapezoid top right
            .segment((trap_base2/2, rect_width/2 + trap_height), (-trap_base2/2, rect_width/2 + trap_height))  # Top of trapezoid
            .segment((-trap_base2/2, rect_width/2 + trap_height), (-rect_length/2, rect_width/2))  # Back to rectangle top left
            .segment((-rect_length/2, rect_width/2), (-rect_length/2, -rect_width/2))  # Left side back to start
            .assemble()  # Convert to face
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00675498/gpt_generated.stl')
